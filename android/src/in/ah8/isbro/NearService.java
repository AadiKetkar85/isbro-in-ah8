package in.ah8.isbro;

import android.Manifest;
import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.location.LocationRequest;
import android.os.Build;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.provider.Settings;
import java.io.IOException;
import java.util.Calendar;
import java.util.Random;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Near alerts with the app closed. Every minute or more it asks the tracker where Bro is. Only if his spot is public
 * does it look up this phone's own position, compare the two here, and forget it. That position is never saved, logged or sent.
 */
public class NearService extends Service {
  private static final String STOP = "stop";
  /** True while Android already shows the note. Showing it again would bring it back after a swipe. */
  private static volatile boolean noted;
  private static final int WATCHING = 1, ALERT = 2;
  private static final long MINUTE = 60_000;
  private static final String[] JOKES = {
    "Stationary object ahead.", "You walked into him, not the other way round.", "Look up. No, lower.", "Quick, before he sits down."
  };
  private final ExecutorService worker = Executors.newSingleThreadExecutor();
  private final Near near = new Near();
  private volatile boolean busy;

  static SharedPreferences saved(Context c) { return c.getSharedPreferences("near", MODE_PRIVATE); }
  static boolean isOn(Context c) { return saved(c).contains("passcode"); }
  static void turnOn(Context c, String passcode) { saved(c).edit().putString("passcode", passcode).apply(); start(c); }
  static void turnOff(Context c) { saved(c).edit().remove("passcode").apply(); c.stopService(new Intent(c, NearService.class)); }
  static void start(Context c) {
    if (c.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) { turnOff(c); return; }
    Intent go = new Intent(c, NearService.class);
    try { if (noted) c.startService(go); else c.startForegroundService(go); } catch (IllegalStateException notAllowedNow) { /* tried again when the app opens */ }
  }

  /** Android insists on a note while an app follows the location with the app closed. Only the person can hide it, on this settings page. Alerts use another channel, so they still come. */
  static Intent hidePage(Context c) {
    return new Intent(Settings.ACTION_CHANNEL_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, c.getPackageName()).putExtra(Settings.EXTRA_CHANNEL_ID, "watching").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
  }
  static boolean noteHidden(Context c) {
    NotificationChannel note = c.getSystemService(NotificationManager.class).getNotificationChannel("watching");
    return note != null && note.getImportance() == NotificationManager.IMPORTANCE_NONE;
  }

  @Override public IBinder onBind(Intent intent) { return null; }

  @Override public void onCreate() {
    near.last = saved(this).getLong("last", 0);
    NotificationManager all = getSystemService(NotificationManager.class);
    all.createNotificationChannel(new NotificationChannel("watching", "Watching for " + Config.NAME, NotificationManager.IMPORTANCE_LOW));
    NotificationChannel alerts = new NotificationChannel("near", Config.NAME + " is near you", NotificationManager.IMPORTANCE_HIGH);
    alerts.enableVibration(true);
    all.createNotificationChannel(alerts);
  }

  @Override public int onStartCommand(Intent intent, int flags, int id) {
    if (!noted) try {
      Notification note = watching();
      if (Build.VERSION.SDK_INT >= 29) startForeground(WATCHING, note, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION); else startForeground(WATCHING, note);
      noted = true;
    } catch (SecurityException | IllegalStateException notAllowedNow) {   // permission taken away, or restarted in the background
      stopSelf();
      return START_NOT_STICKY;
    }
    if (intent != null && STOP.equals(intent.getAction())) turnOff(this);
    if (!isOn(this)) { stopSelf(); return START_NOT_STICKY; }
    if (!busy) {
      busy = true;
      PowerManager.WakeLock awake = getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "isbro:near");
      awake.acquire(MINUTE);
      worker.execute(() -> {
        long next = 5 * MINUTE;
        try { next = look(); } catch (IOException | JSONException offline) { /* tried again later */ } finally {
          busy = false;
          if (isOn(this)) again(next); else stopSelf();
          if (awake.isHeld()) awake.release();
        }
      });
    }
    return START_STICKY;
  }

  @Override public void onDestroy() {
    noted = false;
    getSystemService(AlarmManager.class).cancel(tick());
    worker.shutdownNow();
  }

  /** One look. Returns how long to wait before the next one. */
  private long look() throws IOException, JSONException {
    int hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY);
    if (hour < Near.WAKE_HOUR) return 20 * MINUTE;
    JSONObject him = status();
    long now = System.currentTimeMillis() / 1000;
    if (him == null || him.isNull("dot") || !Near.fresh(him.optLong("seen_at"), now)) return 3 * MINUTE;
    Location me = position();
    if (me == null) return 2 * MINUTE;
    JSONObject dot = him.getJSONObject("dot");
    double metres = Near.metresApart(dot.getDouble("lat"), dot.getDouble("lon"), me.getLatitude(), me.getLongitude());
    if (near.step(metres, me.hasAccuracy() ? me.getAccuracy() : 1e9, now, hour)) {
      saved(this).edit().putLong("last", near.last).apply();
      alert();
    }
    // Often only when they could meet soon. The free server plan allows about 500,000 looks a month for everyone.
    return metres > 3000 ? 10 * MINUTE : metres > 1000 || near.near ? 3 * MINUTE : metres > 400 ? 2 * MINUTE : MINUTE;
  }

  /** Null when the passcode has changed, which turns the alerts off. */
  private JSONObject status() throws IOException, JSONException {
    try {
      JSONObject him = Status.get(saved(this).getString("passcode", ""), 15_000);
      NewsJob.heard(this, him);
      return him;
    } catch (Status.WrongPasscode changed) {
      saved(this).edit().remove("passcode").apply();
      return null;
    }
  }

  /** This phone's position now, or null if it can't be found within 25 seconds. */
  @SuppressWarnings("deprecation")
  private Location position() {
    if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) return null;
    LocationManager gps = getSystemService(LocationManager.class);
    String source = Build.VERSION.SDK_INT >= 31 && gps.hasProvider(LocationManager.FUSED_PROVIDER) ? LocationManager.FUSED_PROVIDER : LocationManager.GPS_PROVIDER;
    CompletableFuture<Location> found = new CompletableFuture<>();
    CancellationSignal cancel = new CancellationSignal();
    LocationListener once = new LocationListener() {
      @Override public void onLocationChanged(Location at) { found.complete(at); }
      @Override public void onStatusChanged(String p, int s, Bundle b) { }
      @Override public void onProviderEnabled(String p) { }
      @Override public void onProviderDisabled(String p) { found.complete(null); }
    };
    try {
      if (Build.VERSION.SDK_INT >= 31) {
        gps.getCurrentLocation(source, new LocationRequest.Builder(0).setQuality(LocationRequest.QUALITY_HIGH_ACCURACY).build(), cancel, Runnable::run, found::complete);
      } else gps.requestSingleUpdate(source, once, Looper.getMainLooper());
      return found.get(25, TimeUnit.SECONDS);
    } catch (InterruptedException stopped) {
      Thread.currentThread().interrupt();
      return null;
    } catch (Exception none) {                            // timed out, or location is switched off
      return null;
    } finally {
      cancel.cancel();
      gps.removeUpdates(once);
    }
  }

  /** Not getForegroundService: that crashes the app if the location permission has been taken away since. */
  private PendingIntent tick() {
    return PendingIntent.getService(this, 0, new Intent(this, NearService.class), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
  }
  /** An alarm, because a plain timer stops while the phone sleeps in a pocket. */
  private void again(long wait) {
    getSystemService(AlarmManager.class).setAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP, SystemClock.elapsedRealtime() + wait, tick());
  }

  private Notification.Builder note(String channel, String title, String text) {
    PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
    return new Notification.Builder(this, channel).setSmallIcon(R.drawable.ic_near).setColor(0xffff6f5e).setContentTitle(title).setContentText(text).setContentIntent(open);
  }
  private Notification watching() {
    PendingIntent off = PendingIntent.getService(this, 1, new Intent(this, NearService.class).setAction(STOP), PendingIntent.FLAG_IMMUTABLE);
    PendingIntent hide = PendingIntent.getActivity(this, 2, hidePage(this), PendingIntent.FLAG_IMMUTABLE);
    return note("watching", "Watching for " + Config.NAME, "Swipe this away, or hide it for good. Alerts still work.")
      .addAction(new Notification.Action.Builder(null, "Hide for good", hide).build())
      .addAction(new Notification.Action.Builder(null, "Turn off", off).build()).build();
  }
  private void alert() {
    String joke = JOKES[new Random().nextInt(JOKES.length)];
    getSystemService(NotificationManager.class).notify(ALERT, note("near", Config.NAME + " is near you", joke).setAutoCancel(true).build());
  }
}
