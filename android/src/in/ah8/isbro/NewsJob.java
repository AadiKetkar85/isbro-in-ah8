package in.ah8.isbro;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import java.io.IOException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Calendar;
import java.util.List;
import java.util.Random;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * "Bro is at AH8" and "Bro left AH8". Android runs this about every 15 minutes, later when the phone sleeps or the app is rarely opened.
 * It needs no location and no lasting note. The widget and the near alerts pass on their answers too, so with those it is quicker.
 */
public class NewsJob extends JobService {
  private static final int JOB = 1, NOTE = 3;

  private static SharedPreferences saved(Context c) { return c.getSharedPreferences("news", MODE_PRIVATE); }
  private static NotificationManager notes(Context c) { return c.getSystemService(NotificationManager.class); }
  static boolean allowed(Context c) { return notes(c).areNotificationsEnabled(); }
  static boolean isOn(Context c) { return saved(c).getBoolean("on", false); }

  static void turnOn(Context c) {
    if (!isOn(c)) {
      saved(c).edit().putBoolean("on", true).remove("side").apply();
      say(c, "AH8 news is on", "I'll tell you when he moves. Could be a while.", System.currentTimeMillis());
    }
    start(c);
  }
  static void turnOff(Context c) {
    saved(c).edit().remove("on").remove("side").apply();
    c.getSystemService(JobScheduler.class).cancel(JOB);
  }
  /** Asking again would start the 15 minutes over, so only when it isn't planned yet. */
  static void start(Context c) {
    JobScheduler jobs = c.getSystemService(JobScheduler.class);
    if (!isOn(c) || jobs.getPendingJob(JOB) != null) return;
    jobs.schedule(new JobInfo.Builder(JOB, new ComponentName(c, NewsJob.class)).setPeriodic(15 * 60_000)
      .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build());
  }

  private Thread asking;
  @Override public boolean onStartJob(JobParameters job) {
    String passcode = Widget.passcode(this);
    if (!isOn(this) || passcode.isEmpty() || News.quiet(Calendar.getInstance().get(Calendar.HOUR_OF_DAY))) return false;
    asking = new Thread(() -> {
      try { heard(this, Status.get(passcode, 15_000)); } catch (Status.WrongPasscode | IOException | JSONException later) { /* asked again next time */ }
      jobFinished(job, false);
    });
    asking.start();
    return true;
  }
  @Override public boolean onStopJob(JobParameters job) { return false; }

  /** Every answer of the tracker comes through here, whoever asked. */
  static synchronized void heard(Context c, JSONObject him) throws JSONException {
    if (!isOn(c)) return;
    SharedPreferences s = saved(c);
    String is = News.side(him.getString("state")), was = s.getString("side", null);
    if (is == null) {                                     // hiding: forget, so coming out of it is never news
      if ("ghost".equals(him.getString("state"))) s.edit().remove("side").apply();
      return;
    }
    if (was == null) { s.edit().putString("side", is).apply(); return; }
    long now = System.currentTimeMillis() / 1000;
    if (!News.ready(was, is, s.getLong("told", 0), now, Calendar.getInstance().get(Calendar.HOUR_OF_DAY))) return;
    boolean in = is.equals("in");
    long entered = 0, left = 0;                           // of his latest visit, and when he left the one before
    JSONArray visits = him.optJSONArray("ah8_visits");
    for (int i = 0; visits != null && i < visits.length(); i++) {
      JSONObject v = visits.getJSONObject(i);
      long from = seconds(v, "entered_at"), to = seconds(v, "left_at");
      entered = Math.max(entered, from); left = Math.max(left, to);
    }
    long at = in ? entered : left, before = in ? left : entered;
    if (at == 0) at = him.optLong("since", now);
    s.edit().putString("side", is).apply();
    if (now - at > News.TOO_OLD_S) return;
    int hour = Instant.ofEpochSecond(at).atZone(ZoneId.systemDefault()).getHour();
    long span = before == 0 ? 0 : Math.max(0, at - before);
    List<String> told = new ArrayList<>(Arrays.asList(s.getString("recent", "").split("\n")));
    told.removeIf(String::isEmpty);
    String line = News.fill(News.pick(News.any(in), News.special(in, hour, span), told, new Random()), span);
    s.edit().putString("recent", String.join("\n", told)).putLong("told", now).apply();
    say(c, News.title(Config.NAME, in), line, at * 1000);
  }
  private static long seconds(JSONObject visit, String key) throws JSONException {
    return visit.isNull(key) ? 0 : OffsetDateTime.parse(visit.getString(key).replace(' ', 'T')).toEpochSecond();
  }

  /** The new one replaces the old one, so there is never a pile. It shows when it happened, not when the phone heard. */
  private static void say(Context c, String title, String line, long when) {
    notes(c).createNotificationChannel(new NotificationChannel("ah8", Config.NAME + " and AH8", NotificationManager.IMPORTANCE_DEFAULT));
    PendingIntent open = PendingIntent.getActivity(c, 0, new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
    notes(c).notify(NOTE, new Notification.Builder(c, "ah8").setSmallIcon(R.drawable.ic_near).setColor(0xffff6f5e).setContentTitle(title).setContentText(line)
      .setStyle(new Notification.BigTextStyle().bigText(line)).setWhen(when).setShowWhen(true).setContentIntent(open).setAutoCancel(true).build());
  }
}
