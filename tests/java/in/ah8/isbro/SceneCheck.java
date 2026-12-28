package in.ah8.isbro;

/** Prints the widget's heading and scene for each state/place given. Used by tests/widget.test.ts. */
public class SceneCheck {
  public static void main(String[] args) {
    for (String a : args) { String[] p = a.split("/", 2); System.out.println(Scene.head(p[0]) + "/" + Scene.of(p[0], p[1])); }
  }
}
