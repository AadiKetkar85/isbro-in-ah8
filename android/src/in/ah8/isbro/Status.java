package in.ah8.isbro;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONException;
import org.json.JSONObject;

/** Asks the tracker where Bro is, for the near alerts and the widget. */
final class Status {
  private static final String STATUS_URL = Config.SERVER + "/status";
  static final class WrongPasscode extends Exception { }
  private Status() { }

  static JSONObject get(String passcode, int timeoutMs) throws IOException, JSONException, WrongPasscode {
    HttpURLConnection c = (HttpURLConnection) new URL(STATUS_URL).openConnection();
    try {
      c.setConnectTimeout(timeoutMs); c.setReadTimeout(timeoutMs); c.setUseCaches(false);
      c.setRequestProperty("x-passcode", passcode);
      int code = c.getResponseCode();
      if (code == 401) throw new WrongPasscode();
      if (code != 200) throw new IOException("status " + code);
      ByteArrayOutputStream body = new ByteArrayOutputStream();
      byte[] part = new byte[4096];
      try (InputStream in = c.getInputStream()) { for (int n; (n = in.read(part)) > 0; ) body.write(part, 0, n); }
      return new JSONObject(body.toString("UTF-8"));
    } finally { c.disconnect(); }
  }
}
