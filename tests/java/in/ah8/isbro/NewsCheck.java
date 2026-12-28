package in.ah8.isbro;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Random;

/** Used by tests/news.test.ts: "ready was is told now hour" prints true or false, "lines in hour span" prints every line, "pick" checks repeats. */
public class NewsCheck {
  public static void main(String[] a) {
    if (a[0].equals("sides")) for (int i = 1; i < a.length; i++) System.out.println(News.side(a[i]));
    if (a[0].equals("ready")) for (int i = 1; i < a.length; i += 5)
      System.out.println(News.ready(a[i].equals("-") ? null : a[i], a[i + 1], Long.parseLong(a[i + 2]), Long.parseLong(a[i + 3]), Integer.parseInt(a[i + 4])));
    if (a[0].equals("lines")) for (int i = 1; i < a.length; i += 3) {
      long span = Long.parseLong(a[i + 2]);
      boolean in = a[i].equals("in");
      List<String> all = new ArrayList<>(News.any(in));
      all.addAll(News.special(in, Integer.parseInt(a[i + 1]), span));
      all.replaceAll((line) -> News.fill(line, span));
      System.out.println(String.join("|", all));
    }
    if (a[0].equals("pick")) {
      Random r = new Random(1);
      List<String> memory = new ArrayList<>(), told = new ArrayList<>();
      int closest = 9999, pairs = 0;
      boolean before = false;
      for (int i = 0; i < 20000; i++) {                   // he comes and goes in turn
        boolean in = i % 2 == 0;
        int hour = r.nextInt(24);
        long span = r.nextInt(400_000) / (in ? 1 : 1 + r.nextInt(200));
        String next = News.pick(News.any(in), News.special(in, hour, span), memory, r);
        boolean special = !News.any(in).contains(next);
        if (special && !News.special(in, hour, span).contains(next)) throw new AssertionError("does not fit: " + next);
        if (special && before) pairs++;
        before = special;
        int last = told.lastIndexOf(next);
        if (last >= 0) closest = Math.min(closest, i - last);
        told.add(next);
      }
      // Only the plain ones: a whole pack goes by before the first repeat.
      List<String> pack = new ArrayList<>(), seen = new ArrayList<>();
      for (int i = 0; i < News.any(true).size(); i++) seen.add(News.pick(News.any(true), List.of(), pack, r));
      System.out.println(new HashSet<>(told).size() + "\n" + (new HashSet<>(seen).size() == News.any(true).size()) + "\n" + pairs + "\n" + closest);
    }
  }
}
