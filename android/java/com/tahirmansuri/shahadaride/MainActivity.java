package com.tahirmansuri.shahadaride;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.IOException;
import java.io.InputStream;

/** Shows the game, which is packed inside the app, in a full-screen WebView. Nothing is loaded from the internet. */
public class MainActivity extends Activity {
  private static final String HOST = "appassets.androidplatform.net";
  private static final int PICK = 7;
  private WebView web;
  private ValueCallback<Uri[]> picked;

  @Override protected void onCreate(Bundle state) {
    super.onCreate(state);
    requestWindowFeature(Window.FEATURE_NO_TITLE);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_FULLSCREEN);
    useCutout();
    web = new WebView(this);
    web.setBackgroundColor(0xFFC81E63);
    web.setOverScrollMode(View.OVER_SCROLL_NEVER);
    web.setVerticalScrollBarEnabled(false);
    web.setHorizontalScrollBarEnabled(false);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setAllowContentAccess(true);
    s.setTextZoom(100);
    web.addJavascriptInterface(new Bridge(), "ShahadaApp");
    web.setWebViewClient(new Client());
    web.setWebChromeClient(new Chrome());
    setContentView(web);
    hideBars();
    web.loadUrl("https://" + HOST + "/index.html");
  }

  /** Lets the picture run up to the edge beside a camera hole (the field is newer than the SDK this is compiled with). */
  private void useCutout() {
    if (Build.VERSION.SDK_INT < 28) return;
    try {
      WindowManager.LayoutParams p = getWindow().getAttributes();
      p.getClass().getField("layoutInDisplayCutoutMode").setInt(p, 1);
      getWindow().setAttributes(p);
    } catch (Exception e) { /* the bars stay black beside the camera */ }
  }

  private void hideBars() {
    getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }

  @Override public void onWindowFocusChanged(boolean has) { super.onWindowFocusChanged(has); if (has) hideBars(); }
  @Override protected void onPause() { js("window.shahadaBack&&shahadaBack('hide')"); web.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); hideBars(); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }

  private void js(String code) { web.evaluateJavascript(code, null); }

  /** Back closes what is open in the game; on the start screen it leaves the app. */
  @Override public void onBackPressed() {
    web.evaluateJavascript("window.shahadaBack?shahadaBack('back'):false", new ValueCallback<String>() {
      @Override public void onReceiveValue(String used) { if (!"true".equals(used)) finish(); }
    });
  }

  /** What the game may ask of the app. */
  private class Bridge {
    @JavascriptInterface public void turn(final boolean lying) {
      runOnUiThread(new Runnable() { @Override public void run() {
        setRequestedOrientation(lying ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT);
      }});
    }
  }

  private class Client extends WebViewClient {
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl();
      if (!HOST.equals(u.getHost())) return null;
      String path = u.getPath() == null || u.getPath().length() < 2 ? "index.html" : u.getPath().substring(1);
      try {
        InputStream in = getAssets().open("www/" + path);
        String type = path.endsWith(".html") ? "text/html" : path.endsWith(".js") ? "text/javascript" : path.endsWith(".css") ? "text/css" : path.endsWith(".woff2") ? "font/woff2" : "application/octet-stream";
        return new WebResourceResponse(type, path.endsWith(".woff2") ? null : "utf-8", in);
      } catch (IOException e) {
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", null, new java.io.ByteArrayInputStream(new byte[0]));
      }
    }
    @SuppressWarnings("deprecation")
    @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
      Uri u = Uri.parse(url);
      if (HOST.equals(u.getHost())) return false;
      try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception e) { /* no browser */ }
      return true;
    }
  }

  private class Chrome extends WebChromeClient {
    @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> done, FileChooserParams p) {
      if (picked != null) picked.onReceiveValue(null);
      picked = done;
      Intent i = new Intent(Intent.ACTION_GET_CONTENT);
      i.addCategory(Intent.CATEGORY_OPENABLE);
      i.setType("audio/*");
      i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
      try { startActivityForResult(i, PICK); } catch (Exception e) { picked = null; return false; }
      return true;
    }
  }

  @Override protected void onActivityResult(int code, int result, Intent data) {
    if (code != PICK || picked == null) return;
    Uri[] out = null;
    if (result == RESULT_OK && data != null) {
      if (data.getClipData() != null) {
        out = new Uri[data.getClipData().getItemCount()];
        for (int k = 0; k < out.length; k++) out[k] = data.getClipData().getItemAt(k).getUri();
      } else if (data.getData() != null) out = new Uri[] { data.getData() };
    }
    picked.onReceiveValue(out);
    picked = null;
  }
}
