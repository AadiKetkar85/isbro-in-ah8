package in.ah8.isbro;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/** When to say that Bro reached or left AH8, and the joke that goes with it. No Android code, so tests/news.test.ts can run it. */
final class News {
  static final int WAKE_HOUR = 7;
  /** A new message at most this often. A change that comes sooner is told later, if it is still true. */
  static final long GAP_S = 20 * 60;
  /** Older changes only update what the phone knows. */
  static final long TOO_OLD_S = 12 * 3600;
  private static final long HOUR = 3600, DAY = 24 * HOUR;
  private News() { }

  /** {time} is how long he stayed, {days} how long he was away. Short and dry: no puns, no exclamation marks. */
  private static final String[]
    IN = {
      "He's actually here.", "Not a drill.", "Go look before he leaves.", "Confirmed. Saw him myself.", "He found the place.",
      "Aa gaya.", "Kisne bulaya isko?", "Lock the door from outside.", "Hide your food.", "Someone's bed is taken.",
      "Proof of life.", "He walked. On purpose.", "Someone get a photo.", "Act normal.", "Zinda hai.", "Dekho kaun aaya.",
      "Rare sighting. Real this time.", "He says he's staying. We'll see.", "Hide the good snacks.", "Mehmaan aa gaye.", "He's already lying down.",
      "Nobody make a big deal of it.", "His room still exists. He checked.", "Attendance: present. Finally.", "Chalo, aa hi gaya.",
      "Charger lene aaya hoga.", "Start the timer.",
      "The bed has filed a complaint.", "Walked here. Needs a week off.", "Furniture delivery.", "Aalas ka brand ambassador aa gaya.",
      "He took breaks on the way.", "Even the tortoise got here first.", "Kumbhkaran on tour.", "One flight of stairs. He wants a medal.",
      "He'll be asleep before you read this.", "Loading since morning. Finally loaded.", "Five minute walk. Took him all day.", "Professional lying-down expert, on site.",
      "Productivity in AH8 just dropped.", "He's here to do nothing, in person.", "Kaam ka na kaaj ka. Par aa gaya.", "Don't offer him a chair. He won't get up.",
      "Say bye to the Wi-Fi.",
    },
    IN_LATE = { "Raat ko hi aayega ye.", "At this hour, obviously.", "He's not leaving tonight.", "Sab so gaye, tab aaya.", "Past 10 PM. His morning.", "Great timing, as always.", "Neend nahi aa rahi thi kya?",
      "Din bhar soya, ab aaya.", "Woke up, saw the moon, came over.", "Owls find him irresponsible.", "Dinner's over. He came anyway.",
      "Couldn't even be late on time." },
    IN_EARLY = { "Before 10 AM. Something is wrong.", "Subah subah? Suspicious.", "He's up. Or he never slept.", "Alarm galti se baj gaya.", "Him and the sun, same time. Weird.",
      "Who dragged him out of bed.", "He thinks it's evening.", "Neend mein chal ke aaya hai.", "Someone lied to him about breakfast." },
    IN_BACK = { "First time in {days} days.", "{days} din baad yaad aaya.", "{days} days. He still knew the way.",
      "{days} days. We'd stopped counting.", "{days} days of excuses. Done.", "After {days} days, a guest appearance.",
      "{days} days to cross one road.", "{days} days. Glaciers move faster.", "{days} days late, zero shame.", "Took {days} days. He calls it a short nap.",
      "{days} days. We nearly rented out his bed." },
    OUT = {
      "That's it. Show's over.", "Nikal gaya.", "Didn't even say bye.", "He said five minutes. He lied.",
      "Back to being a rumour.", "Bed's free.", "Gaya. Phir se.", "Till next time, whenever that is.",
      "Blink and you miss him.", "Left. No reason given.", "Charger leke nikal gaya.", "That was the trailer.", "Gone before the noodles were ready.",
      "Kahan gaya? Pata nahi.", "We tried.", "He'll say he was here all day.", "Shortest goodbye in history.", "Bhaag gaya.", "Room's quiet again.",
      "See you next season.", "Check your chargers.", "Nobody noticed. I did.",
      "Did nothing. Left tired.", "Contribution today: zero.", "Came, lay down, left.", "He left his plate. Obviously.",
      "Kaam bola, gayab ho gaya.", "Someone mentioned work. He ran.", "Fastest he's moved all year.", "Average IQ of AH8 just went up.",
      "The mattress can breathe again.", "Loyalty of a hostel cat. Less useful.", "Ghosted an entire building.",
    },
    OUT_SHORT = { "Stayed {time}. Why even come.", "{time}. Bas?", "{time}. Barely sat down.",
      "{time}. The lift took longer.", "{time}. That counts as a visit, apparently.", "{time}. Shoes never came off.",
      "{time}. Even his naps are longer.", "{time}. Loading screens last longer.", "{time}. Commitment level: noodles.", "{time}. Aaya hi kyun tha." },
    OUT_LONG = { "{time}. Should start paying rent.", "Stayed {time}. Respect.", "{time}. He nearly moved in.",
      "{time}. Kya baat hai.", "{time}. Who is this guy.", "{time} without leaving. Check the records.", "{time}. He'll need a day off.",
      "{time}, mostly horizontal.", "{time}. Moved twice.", "{time}. The bed wants overtime.", "{time}. Zero steps recorded." };

  /** "in", "out", or null when nothing is known or he is hiding. */
  static String side(String state) {
    switch (state) {
      case "at_ah8": return "in";
      case "at_home": case "on_campus": case "off_campus": case "out_of_range": return "out";
      default: return null;
    }
  }
  static boolean quiet(int hour) { return hour < WAKE_HOUR; }
  /** True when the change from one side to the other may be told now. Otherwise it waits: nothing is written down until it is told. */
  static boolean ready(String was, String is, long told, long now, int hour) {
    return was != null && !was.equals(is) && !quiet(hour) && now - told >= GAP_S;
  }

  static String title(String name, boolean in) { return name + (in ? " is at AH8" : " left AH8"); }

  /** @param hour of the change  @param span seconds: how long he was away before arriving, or how long he stayed. 0 when unknown */
  static String fill(String line, long span) { return line.replace("{time}", time(span)).replace("{days}", String.valueOf(span / DAY)); }
  /** The lines that fit any visit. */
  static List<String> any(boolean in) { return List.of(in ? IN : OUT); }
  /** The lines that fit only a visit like this one: late, early, after days away, short or long. */
  static List<String> special(boolean in, int hour, long span) {
    List<String> fit = new ArrayList<>();
    if (in && (hour >= 22 || hour < 4)) fit.addAll(List.of(IN_LATE));
    if (in && hour >= 4 && hour < 10) fit.addAll(List.of(IN_EARLY));
    if (in && span >= 2 * DAY) fit.addAll(List.of(IN_BACK));
    if (!in && span > 0 && span < HOUR) fit.addAll(List.of(OUT_SHORT));
    if (!in && span >= 6 * HOUR) fit.addAll(List.of(OUT_LONG));
    return fit;
  }
  private static boolean isSpecial(String line) {
    for (String[] some : new String[][] {IN_LATE, IN_EARLY, IN_BACK, OUT_SHORT, OUT_LONG}) if (List.of(some).contains(line)) return true;
    return false;
  }
  /**
   * A random line, shuffled like a pack of cards: none comes again before all that fit have been told, and then the older half goes first.
   * Two special ones never follow each other. {@code told} is oldest first, and is updated.
   */
  static String pick(List<String> any, List<String> special, List<String> told, Random random) {
    boolean plain = special.isEmpty() || !told.isEmpty() && isSpecial(told.get(told.size() - 1)) || random.nextInt(5) < 2;
    List<String> pack = plain ? any : special, left = new ArrayList<>(pack);
    left.removeAll(told);
    if (left.isEmpty()) {
      List<String> used = new ArrayList<>(told);
      used.retainAll(pack);
      left = used.subList(0, (used.size() + 1) / 2);
      told.removeAll(new ArrayList<>(left));
    }
    String line = left.get(random.nextInt(left.size()));
    told.add(line);
    return line;
  }
  static String time(long s) {
    long minutes = Math.max(1, s / 60), hours = minutes / 60;
    return hours == 0 ? minutes + " min" : hours >= 48 ? hours / 24 + " days" : hours + (hours == 1 ? " hour" : " hours");
  }
}
