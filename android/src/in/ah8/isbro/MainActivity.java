package in.ah8.isbro;

import android.Manifest;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.WindowInsets;
import android.webkit.GeolocationPermissions;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Shows the tracker, whose pages are inside the app. Only the status itself comes from the internet. */
public class MainActivity extends Activity {
  /** Google keeps this name free for apps to serve their own files under, so the pages get a normal https address. */
  private static final String HOST = "appassets.androidplatform.net";
  private WebView web;

  @Override protected void onCreate(Bundle saved) {
    super.onCreate(saved);
    web = new WebView(this);
    web.setBackgroundColor(getColor(R.color.frame));
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(false);
    web.setWebViewClient(new Pages());
    web.addJavascriptInterface(new Phone(), "Phone");     // safe: this view only ever opens our own pages
    web.setWebChromeClient(new WebChromeClient() {
      @Override public void onGeolocationPermissionsShowPrompt(String origin, GeolocationPermissions.Callback answer) {
        answer.invoke(origin, HOST.equals(Uri.parse(origin).getHost()) && has(Manifest.permission.ACCESS_FINE_LOCATION), false);
      }
    });

    FrameLayout frame = new FrameLayout(this);
    frame.setBackgroundColor(getColor(R.color.frame));
    frame.addView(web);
    if (Build.VERSION.SDK_INT >= 30) {                    // keep clear of the status bar, the notch and the keyboard
      getWindow().setDecorFitsSystemWindows(false);
      frame.setOnApplyWindowInsetsListener((v, insets) -> {
        Insets i = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
        v.setPadding(i.left, i.top, i.right, i.bottom);
        return WindowInsets.CONSUMED;
      });
    }
    setContentView(frame);
    if (saved == null || web.restoreState(saved) == null) web.loadUrl("https://" + HOST + "/tracker.html");
  }

  @Override protected void onSaveInstanceState(Bundle out) { super.onSaveInstanceState(out); web.saveState(out); }
  @Override protected void onPause() { web.onPause(); super.onPause(); }
  @Override protected void onResume() {
    super.onResume(); web.onResume();
    if (NearService.isOn(this)) NearService.start(this);  // it may have stopped, for example after a restart of the phone
    NewsJob.start(this);
  }
  @Override protected void onStop() { super.onStop(); Widget.refresh(this); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

  private boolean has(String permission) { return checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED; }
  private List<String> missing() {
    List<String> all = new ArrayList<>();
    if (!has(Manifest.permission.ACCESS_FINE_LOCATION)) {
      all.add(Manifest.permission.ACCESS_FINE_LOCATION); all.add(Manifest.permission.ACCESS_COARSE_LOCATION);
    }
    if (Build.VERSION.SDK_INT >= 33 && !has(Manifest.permission.POST_NOTIFICATIONS)) all.add(Manifest.permission.POST_NOTIFICATIONS);
    return all;
  }
  private void tellWhere() { web.evaluateJavascript("whereChanged('" + (has(Manifest.permission.ACCESS_FINE_LOCATION) ? "on" : "blocked") + "')", null); }
  private void tellPage(String now) { web.evaluateJavascript("nearChanged('" + now + "')", null); }
  private void newsAnswered() {
    boolean ok = NewsJob.allowed(this);
    if (ok) NewsJob.turnOn(this);
    web.evaluateJavascript("newsChanged('" + (ok ? "on" : "blocked") + "')", null);
  }
  private String passcode = "";
  private void begin() {
    NearService.turnOn(this, passcode);
    tellPage("on");
  }
  @Override public void onRequestPermissionsResult(int request, String[] names, int[] answers) {
    if (names.length == 0) return;                        // the question was interrupted
    if (request == 2) { tellWhere(); return; }
    if (request == 3) { newsAnswered(); return; }
    if (missing().isEmpty()) begin(); else tellPage("blocked");
  }

  /** What the page can ask of the phone, for the near alerts and the widget. */
  private final class Phone {
    @JavascriptInterface public void passcode(String code) { Widget.passcode(MainActivity.this, code); }
    @JavascriptInterface public boolean addWidget() { return Widget.add(MainActivity.this); }
    @JavascriptInterface public String near() { return NearService.isOn(MainActivity.this) ? "on" : "off"; }
    @JavascriptInterface public boolean noteHidden() { return NearService.noteHidden(MainActivity.this); }
    @JavascriptInterface public void hideNote() { startActivity(NearService.hidePage(MainActivity.this)); }
    @JavascriptInterface public String news() { return NewsJob.isOn(MainActivity.this) && NewsJob.allowed(MainActivity.this) ? "on" : "off"; }
    @JavascriptInterface public void newsOff() { NewsJob.turnOff(MainActivity.this); }
    @JavascriptInterface public void newsOn() {
      runOnUiThread(() -> {
        if (Build.VERSION.SDK_INT >= 33 && !has(Manifest.permission.POST_NOTIFICATIONS)) requestPermissions(new String[] {Manifest.permission.POST_NOTIFICATIONS}, 3);
        else newsAnswered();
      });
    }
    @JavascriptInterface public void askWhere() {
      runOnUiThread(() -> {
        if (has(Manifest.permission.ACCESS_FINE_LOCATION)) tellWhere();
        else requestPermissions(new String[] {Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, 2);
      });
    }
    @JavascriptInterface public void nearOff() { NearService.turnOff(MainActivity.this); }
    @JavascriptInterface public void nearOn(String code) {
      runOnUiThread(() -> {
        passcode = code;
        List<String> ask = missing();
        if (ask.isEmpty()) begin(); else requestPermissions(ask.toArray(new String[0]), 1);
      });
    }
  }

  private static String typeOf(String path) {
    switch (path.substring(path.lastIndexOf('.') + 1)) {
      case "html": return "text/html";
      case "css": return "text/css";
      case "js": return "text/javascript";
      case "png": return "image/png";
      case "woff2": return "font/woff2";
      default: return null;
    }
  }

  private final class Pages extends WebViewClient {
    @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
      Uri url = request.getUrl();
      if (!HOST.equals(url.getHost())) return null;
      String path = url.getPath() == null ? "" : url.getPath().substring(1);
      String type = typeOf(path);
      try {
        if (type != null) return new WebResourceResponse(type, type.startsWith("text/") ? "utf-8" : null, getAssets().open("web/" + path));
      } catch (IOException missing) { /* falls through to 404 */ }
      return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
    }

    /** Our own pages stay here. Traccar and its store page open outside. Nothing else opens at all. */
    @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
      Uri url = request.getUrl();
      if ("https".equals(url.getScheme()) && HOST.equals(url.getHost())) return false;
      boolean settings = "org.traccar.client".equals(url.getScheme());
      if (settings || "https".equals(url.getScheme()) && "play.google.com".equals(url.getHost())) {
        Intent open = new Intent(Intent.ACTION_VIEW, url);
        if (settings) open.setPackage("org.traccar.client");      // the settings hold his phone's id: Traccar only
        try {
          startActivity(open);
        } catch (ActivityNotFoundException e) {
          Toast.makeText(MainActivity.this, settings ? "Install Traccar Client first (step 1)" : "Can't open the Play Store", Toast.LENGTH_LONG).show();
        }
      }
      return true;
    }
  }
}
