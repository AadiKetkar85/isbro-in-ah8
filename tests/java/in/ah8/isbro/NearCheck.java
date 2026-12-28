package in.ah8.isbro;

import java.util.Scanner;

/** Reads one case a line and prints 1 for an alert, 0 for none. Used by tests/near.test.ts. */
public class NearCheck {
  public static void main(String[] args) {
    Scanner in = new Scanner(System.in).useLocale(java.util.Locale.ROOT);
    Near near = new Near();
    StringBuilder out = new StringBuilder();
    while (in.hasNext()) {
      double lat = in.nextDouble(), lon = in.nextDouble();
      long seen = in.nextLong();
      double lat2 = in.nextDouble(), lon2 = in.nextDouble(), acc = in.nextDouble();
      long now = in.nextLong();
      int hour = in.nextInt();
      boolean alert = Near.fresh(seen, now) && near.step(Near.metresApart(lat, lon, lat2, lon2), acc, now, hour);
      out.append(alert ? '1' : '0');
    }
    System.out.println(out);
  }
}
