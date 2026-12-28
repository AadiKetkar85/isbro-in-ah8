package in.ah8.isbro;

/** Decides when to say "Bro is near you". The same rule as web/near.js, where the numbers are explained. */
final class Near {
  static final double ALERT_M = 100, APART_M = 250, ACCURACY_M = 100;
  static final long GAP_S = 30 * 60, FRESH_S = 45 * 60;
  static final int WAKE_HOUR = 7;

  boolean near;
  long last;

  static double metresApart(double lat, double lon, double lat2, double lon2) {
    double x = (lon2 - lon) * 111195 * Math.cos(lat * Math.PI / 180), y = (lat2 - lat) * 111195;
    return Math.sqrt(x * x + y * y);
  }

  static boolean fresh(long seenAt, long now) { return now - seenAt <= FRESH_S; }

  /** True when it is time for an alert. Only call it with a spot of his that is fresh. */
  boolean step(double metres, double accuracy, long now, int hour) {
    if (!(accuracy <= ACCURACY_M)) return false;
    if (metres > APART_M) near = false;
    if (metres > ALERT_M || near) return false;
    near = true;
    if (hour < WAKE_HOUR || now - last < GAP_S) return false;
    last = now;
    return true;
  }
}
