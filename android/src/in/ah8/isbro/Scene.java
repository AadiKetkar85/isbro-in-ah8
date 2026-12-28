package in.ah8.isbro;

/** Which heading and which animation the widget shows. The scenes match describe() in web/tracker.js; tests/widget.test.ts checks it. */
final class Scene {
  private Scene() { }

  static String head(String state) {
    switch (state) {
      case "at_ah8": return "AT AH8";
      case "waiting": return "WAITING";                   // nothing is known yet, so "not at AH8" could be wrong
      case "ghost": return "GHOST MODE";
      default: return "NOT AT AH8";
    }
  }
  static String of(String state, String place) {
    switch (state) {
      case "at_ah8": return "ah8";
      case "at_home": return "home";
      case "off_campus": return "away";
      case "out_of_range": return "out";
      case "ghost": return "ghost";
      case "on_campus": break;
      default: return "waiting";
    }
    switch (place == null ? "" : place) {
      case "hostel": return "confused";
      case "amess": case "cmess": case "dmess": case "gaja": return "mess";
      case "bdome": case "nab": case "dspine": case "library": case "shops": case "sac":
      case "basketball": case "cricket": case "football": return place;
      default: return "walk";
    }
  }
}
