package in.ah8.isbro;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.provider.Settings;
import android.view.View;
import android.widget.RemoteViews;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Calendar;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import java.util.Scanner;
import org.json.JSONException;
import org.json.JSONObject;

/** The home screen widget: "AT AH8" or "NOT AT AH8", and Lil Bro doing what Bro is doing. A tap makes him do something random; the next tap, or 5 seconds, brings him back. */
public class Widget extends AppWidgetProvider {
  private static final String LOOK = "look", TAP = "tap", BACK = "back";
  private static final long EVERY = 5 * 60_000, TOO_OLD = 6 * 3600_000L, FUN_FOR = 5_000;
  private static final int W = 46, H = 44, FRAMES = 8, SCALE = 7, SKY_FRAMES = 12, SKIES = 4;

  private static SharedPreferences saved(Context c) { return c.getSharedPreferences("widget", Context.MODE_PRIVATE); }
  private static ComponentName me(Context c) { return new ComponentName(c, Widget.class); }
  private static Intent look(Context c) { return new Intent(c, Widget.class).setAction(LOOK); }
  private static PendingIntent tick(Context c) { return PendingIntent.getBroadcast(c, 0, look(c), PendingIntent.FLAG_IMMUTABLE); }

  /** The app's page hands over the passcode once the tracker has accepted it, or "" when it is no longer right. */
  static void passcode(Context c, String code) {
    SharedPreferences s = saved(c);
    if (code.equals(s.getString("passcode", ""))) return;
    s.edit().clear().putString("passcode", code).apply();
    refresh(c);
  }
  static String passcode(Context c) { return saved(c).getString("passcode", ""); }
  /** Asks the phone to put the widget on the home screen. False if its launcher can't be asked; then it is only in the launcher's own list. */
  static boolean add(Context c) {
    AppWidgetManager all = c.getSystemService(AppWidgetManager.class);
    try {
      return all != null && all.isRequestPinAppWidgetSupported() && all.requestPinAppWidget(me(c), null, null);
    } catch (IllegalStateException notOnScreen) { return false; }
  }
  static void refresh(Context c) { c.sendBroadcast(look(c)); }

  /** Added to a home screen, the phone restarted, or half an hour passed. */
  @Override public void onUpdate(Context c, AppWidgetManager all, int[] ids) {
    // Not a waking alarm: while the phone sleeps it waits, and runs when the screen is next used.
    c.getSystemService(AlarmManager.class).setInexactRepeating(AlarmManager.ELAPSED_REALTIME, SystemClock.elapsedRealtime() + EVERY, EVERY, tick(c));
    work(c, true);
  }
  @Override public void onDisabled(Context c) { c.getSystemService(AlarmManager.class).cancel(tick(c)); }
  @Override public void onReceive(Context c, Intent intent) {
    if (LOOK.equals(intent.getAction())) work(c, false);
    else if (TAP.equals(intent.getAction())) later(() -> tapped(c));
    else if (BACK.equals(intent.getAction())) later(() -> show(c, false));
    else super.onReceive(c, intent);
  }

  private void later(Runnable job) {
    PendingResult done = goAsync();
    new Thread(() -> { try { job.run(); } finally { done.finish(); } }).start();
  }

  /** One tap plays the next of the forty, in a shuffled order that is remembered, so none repeats until all have played. The tap after it goes back to what he is really doing. */
  private static synchronized void tapped(Context c) {
    SharedPreferences s = saved(c);
    if (s.getBoolean("playing", false)) {
      s.edit().putLong("tapped", 0).apply();
      show(c, true);
      return;
    }
    try {
      List<String> left = new ArrayList<>(Arrays.asList(s.getString("left", "").split(",")));
      left.removeIf(String::isEmpty);
      if (left.isEmpty()) {
        for (Iterator<String> k = json(c, "fun/fun.json").keys(); k.hasNext(); ) left.add(k.next());
        Collections.shuffle(left);
        if (left.get(left.size() - 1).equals(s.getString("fun", ""))) Collections.swap(left, 0, left.size() - 1);
      }
      String next = left.remove(left.size() - 1);
      s.edit().putString("left", String.join(",", left)).putString("fun", next).putLong("tapped", System.currentTimeMillis()).apply();
    } catch (IOException | JSONException broken) { throw new IllegalStateException(broken); }
    show(c, true);
    // Back by itself. A newer tap moves the time on, so an older timer then changes nothing.
    Context app = c.getApplicationContext();
    new Handler(Looper.getMainLooper()).postDelayed(() -> new Thread(() -> show(app, false)).start(), FUN_FOR);
    // The same again as an alarm, in case Android has stopped the app by then.
    c.getSystemService(AlarmManager.class).set(AlarmManager.ELAPSED_REALTIME, SystemClock.elapsedRealtime() + FUN_FOR,
      PendingIntent.getBroadcast(c, 2, new Intent(c, Widget.class).setAction(BACK), PendingIntent.FLAG_IMMUTABLE));
  }

  private void work(Context c, boolean redraw) {
    if (AppWidgetManager.getInstance(c).getAppWidgetIds(me(c)).length == 0) return;
    later(() -> {
      if (redraw) show(c, true);                          // what was known before, while the new answer loads
      ask(c);
      show(c, false);
    });
  }

  private static void ask(Context c) {
    SharedPreferences s = saved(c);
    String passcode = s.getString("passcode", "");
    if (passcode.isEmpty()) return;
    try {
      JSONObject him = Status.get(passcode, 4_000);       // Android allows a widget about ten seconds in all
      s.edit().putString("state", him.getString("state")).putString("place", him.isNull("place") ? "" : him.getString("place")).putLong("at", System.currentTimeMillis()).apply();
      NewsJob.heard(c, him);
    } catch (Status.WrongPasscode changed) {
      s.edit().clear().apply();
    } catch (IOException | JSONException offline) { /* the last answer stays, until it is too old */ }
  }

  private static synchronized void show(Context c, boolean always) {
    SharedPreferences s = saved(c);
    boolean locked = s.getString("passcode", "").isEmpty(), old = System.currentTimeMillis() - s.getLong("at", 0) > TOO_OLD;
    String state = locked || old ? "waiting" : s.getString("state", "waiting");
    String head = locked ? "OPEN APP" : s.contains("at") && old ? "NO SIGNAL" : Scene.head(state);
    try {
      JSONObject speeds = speeds(c), fun = json(c, "fun/fun.json").optJSONObject(s.getString("fun", ""));
      if (Math.abs(System.currentTimeMillis() - s.getLong("tapped", 0)) >= FUN_FOR) fun = null;   // back to what he is really doing
      List<String> same = new ArrayList<>();
      String base = Scene.of(state, s.getString("place", ""));
      for (Iterator<String> k = speeds.keys(); k.hasNext(); ) { String n = k.next(); if (n.equals(base) || n.startsWith(base + "-")) same.add(n); }
      String scene = same.get(Calendar.getInstance().get(Calendar.HOUR_OF_DAY) % same.size());   // a different one each hour
      if (fun != null) scene = s.getString("fun", "");
      String now = head + "/" + scene;
      if (!always && now.equals(s.getString("shown", ""))) return;      // redrawing would restart the animation
      AppWidgetManager.getInstance(c).updateAppWidget(me(c), fun == null
        ? views(c, head, "web/sprites/mini-" + scene + ".png", speeds.getInt(scene), "", head.equals("AT AH8") ? 2 : head.equals("GHOST MODE") ? 1 : 0, locked)
        : views(c, head, "fun/" + scene + ".png", fun.getInt("speed"), fun.getString("say"), Math.floorMod(scene.hashCode(), SKIES), locked));
      s.edit().putString("shown", now).putBoolean("playing", fun != null).apply();
    } catch (IOException | JSONException broken) { throw new IllegalStateException(broken); }   // the app's own files are missing
  }

  private static RemoteViews views(Context c, String head, String file, int perSecond, String say, int sky, boolean locked) throws IOException {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
    v.setImageViewBitmap(R.id.head, heading(c, head));
    v.setContentDescription(R.id.head, Config.NAME + ": " + head + ". Open Is Bro in AH8?");
    PendingIntent open = PendingIntent.getActivity(c, 0, new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
    v.setOnClickPendingIntent(R.id.head, open);
    v.setContentDescription(android.R.id.background, say.isEmpty() ? "Make Lil Bro do something fun" : "Show what " + Config.NAME + " is doing");
    v.setOnClickPendingIntent(android.R.id.background, locked ? open
      : PendingIntent.getBroadcast(c, 1, new Intent(c, Widget.class).setAction(TAP).addFlags(Intent.FLAG_RECEIVER_FOREGROUND), PendingIntent.FLAG_IMMUTABLE));
    v.setViewVisibility(R.id.say, say.isEmpty() ? View.GONE : View.VISIBLE);
    if (!say.isEmpty()) { v.setImageViewBitmap(R.id.say, words(c, say, "fonts/bitcount.ttf", 0xff2b1e26)); v.setContentDescription(R.id.say, say); }
    v.removeAllViews(R.id.him);
    v.setInt(R.id.him, "setFlipInterval", 1000 / perSecond);
    boolean calm = Settings.Global.getFloat(c.getContentResolver(), Settings.Global.ANIMATOR_DURATION_SCALE, 1) == 0;
    Bitmap strip;
    try (InputStream in = c.getAssets().open(file)) { strip = BitmapFactory.decodeStream(in); }
    for (int i = 0; i < (calm ? 1 : FRAMES); i++) {
      RemoteViews frame = new RemoteViews(c.getPackageName(), R.layout.widget_frame);
      frame.setImageViewBitmap(R.id.frame, Bitmap.createScaledBitmap(Bitmap.createBitmap(strip, i * W, 0, W, H), W * SCALE, H * SCALE, false));
      v.addView(R.id.him, frame);
    }
    v.removeAllViews(R.id.sky);
    for (int i = 0; i < (calm ? 1 : SKY_FRAMES); i++) {
      RemoteViews frame = new RemoteViews(c.getPackageName(), R.layout.widget_sky);
      frame.setImageViewResource(R.id.frame, c.getResources().getIdentifier("sky_" + sky + "_" + i, "drawable", c.getPackageName()));
      v.addView(R.id.sky, frame);
    }
    return v;
  }

  /** The app's heading: white letters with a pink and a blue edge. */
  private static Bitmap heading(Context c, String text) { return words(c, text, "fonts/zen-dots.ttf", 0xffff07e8, 0xff00e1ff, 0xffffffff); }

  /** Text as a picture, because a widget can't use the app's own fonts. One colour, or a right edge, a left edge and a front. */
  private static Bitmap words(Context c, String text, String font, int... colors) {
    Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    p.setTypeface(Typeface.createFromAsset(c.getAssets(), font));
    p.setTextSize(56);
    Bitmap b = Bitmap.createBitmap((int) Math.max(300, p.measureText(text) + 12), 66, Bitmap.Config.ARGB_8888);
    Canvas canvas = new Canvas(b);
    float x = (b.getWidth() - p.measureText(text)) / 2;
    for (int i = 0; i < colors.length; i++) {
      p.setColor(colors[i]);
      canvas.drawText(text, x + (i == colors.length - 1 ? 0 : i == 0 ? 4 : -4), 52, p);
    }
    return b;
  }

  /** Every animation and its frames per second, from the lists the art scripts write. */
  private static JSONObject speeds(Context c) throws IOException, JSONException {
    JSONObject all = new JSONObject();
    for (String file : new String[] {"sprites.js", "more.js"}) {
      JSONObject some = json(c, "web/sprites/" + file);
      for (Iterator<String> k = some.keys(); k.hasNext(); ) { String n = k.next(); all.put(n, some.getInt(n)); }
    }
    return all;
  }
  /** The list inside one of the app's own files, without any script around it. */
  private static JSONObject json(Context c, String file) throws IOException, JSONException {
    try (InputStream in = c.getAssets().open(file); Scanner text = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
      String t = text.next();
      return new JSONObject(t.substring(t.indexOf('{'), t.lastIndexOf('}') + 1));
    }
  }
}
