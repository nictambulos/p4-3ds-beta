package com.nictambulos.p4sd;
import android.app.*; import android.content.*; import android.database.Cursor; import android.graphics.*; import android.graphics.drawable.*; import android.net.Uri; import android.os.*; import android.provider.*; import android.view.*; import android.widget.*;
import java.io.*;
public class Principal extends Activity implements Nucleo.Aviso {
    static final int AM = 0xFFFFD600, NE = 0xFF18161A, RO = 0xFFE0261C; final Uri[] uri = new Uri[3]; final Button[] bo = new Button[3]; final TextView[] que = new TextView[3];
    Button ya; ProgressBar ba; TextView tx; volatile boolean cancela; boolean corre; PowerManager.WakeLock wl;
    int dp(float v) { return Math.round(v * getResources().getDisplayMetrics().density); }
    TextView texto(String s, float t, int c, boolean n) { TextView v = new TextView(this); v.setText(s); v.setTextSize(t); v.setTextColor(c); if (n) v.setTypeface(Typeface.DEFAULT_BOLD); return v; }
    Button boton(String s, int f, int c) { Button b = new Button(this); b.setText(s); b.setAllCaps(false); b.setTextSize(16); b.setTextColor(c); b.setTypeface(Typeface.DEFAULT_BOLD); GradientDrawable g = new GradientDrawable(); g.setColor(f); g.setCornerRadius(dp(4)); b.setBackground(new RippleDrawable(android.content.res.ColorStateList.valueOf(0x44888888), g, null)); return b; }
    LinearLayout.LayoutParams lp(int arriba) { LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, -2); p.topMargin = dp(arriba); return p; }
    @Override protected void onCreate(Bundle b) {
        super.onCreate(b); getWindow().setStatusBarColor(NE); getWindow().setNavigationBarColor(NE);
        LinearLayout l = new LinearLayout(this); l.setOrientation(LinearLayout.VERTICAL); l.setPadding(dp(20), dp(20), dp(20), dp(28));
        l.addView(texto("Persona 4 para 3DS", 26, NE, true)); l.addView(texto("Prepara la SD con tu propia ISO · beta", 15, NE, false));
        String[] t = {"1. Tu ISO de Persona 4 de PS2, versión americana (SLUS-21782)", "2. La SD de la 3DS, puesta en el móvil o en un lector USB. Elige la tarjeta, no una carpeta de dentro", "3. Tu Persona4Port.3dsx original. Si ya está en la SD, sáltate este paso"}, q = {"Elegir la ISO", "Elegir la SD", "Elegir el .3dsx"};
        for (int i = 0; i < 3; i++) { final int k = i; l.addView(texto(t[i], 15, NE, true), lp(20)); bo[i] = boton(q[i], NE, Color.WHITE); bo[i].setOnClickListener(new View.OnClickListener() { public void onClick(View v) { elige(k); } }); l.addView(bo[i], lp(6)); que[i] = texto("Sin elegir", 14, NE, false); l.addView(que[i], lp(4)); }
        ya = boton("Preparar la SD", RO, Color.WHITE); ya.setTextSize(19); ya.setMinHeight(dp(56)); ya.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { pulsa(); } }); l.addView(ya, lp(26));
        ba = new ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal); ba.setMax(1000); ba.setProgressTintList(android.content.res.ColorStateList.valueOf(NE)); l.addView(ba, lp(14));
        tx = texto("Esta app no lleva el juego ni lo descarga: ordena los archivos de tu propia copia. Tus partidas no se tocan.\n\nHecha con Claude (IA). Sin relación con ATLUS ni SEGA.", 15, NE, false); l.addView(tx, lp(8));
        ScrollView s = new ScrollView(this); s.setFillViewport(true); s.setBackgroundColor(AM); s.setFitsSystemWindows(true); s.addView(l); setContentView(s);
        if (b != null) for (int i = 0; i < 3; i++) pon(i, (Uri) b.getParcelable("u" + i));
    }
    @Override protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); for (int i = 0; i < 3; i++) b.putParcelable("u" + i, uri[i]); }
    void elige(int k) {
        Intent i = new Intent(k == 1 ? Intent.ACTION_OPEN_DOCUMENT_TREE : Intent.ACTION_OPEN_DOCUMENT); if (k != 1) { i.addCategory(Intent.CATEGORY_OPENABLE); i.setType("*/*"); } else i.putExtra("android.content.extra.SHOW_ADVANCED", true);
        try { startActivityForResult(i, k); } catch (ActivityNotFoundException e) { di("Este móvil no tiene el selector de archivos de Android."); }
    }
    @Override protected void onActivityResult(int k, int r, Intent d) { if (r == RESULT_OK && d != null && d.getData() != null && k < 3) pon(k, d.getData()); }
    void pon(int k, Uri u) {
        if (u == null) return; uri[k] = u; String n = null;
        try { Uri q = k == 1 ? DocumentsContract.buildDocumentUriUsingTree(u, DocumentsContract.getTreeDocumentId(u)) : u; Cursor c = getContentResolver().query(q, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null); if (c != null) { if (c.moveToFirst()) n = c.getString(0); c.close(); } } catch (RuntimeException e) { }
        que[k].setText("✓ " + (n == null ? "Elegido" : n));
    }
    void pulsa() {
        if (corre) { cancela = true; di("Cancelando…"); return; } if (uri[0] == null || uri[1] == null) { di("Elige primero la ISO y la SD."); return; }
        corre = true; cancela = false; for (Button x : bo) x.setEnabled(false); ya.setText("Cancelar"); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        wl = ((PowerManager) getSystemService(POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "p4sd:copia"); wl.acquire(3 * 3600 * 1000L); new Thread() { @Override public void run() { trabaja(); } }.start();
    }
    void trabaja() {
        String m = null; ParcelFileDescriptor p = null; FileInputStream f = null; InputStream s = null;
        try {
            byte[] parche = Nucleo.todo(getAssets().open("parche.bin")); try { p = getContentResolver().openFileDescriptor(uri[0], "r"); } catch (Exception e) { } if (p == null) throw new Nucleo.Fallo("No puedo abrir la ISO."); f = new FileInputStream(p.getFileDescriptor());
            try { f.getChannel().position(0); } catch (IOException e) { throw new Nucleo.Fallo("La ISO tiene que estar guardada en el móvil, no en la nube."); }
            if (uri[2] != null) s = getContentResolver().openInputStream(uri[2]); new Nucleo(new SdSaf(getContentResolver(), uri[1]), this, parche).prepara(f.getChannel(), s);
        } catch (Nucleo.Fallo e) { m = e.getMessage(); } catch (Throwable e) { android.util.Log.e("p4sd", "fallo", e); m = "Algo falló: " + e.getMessage() + ". Revisa que la SD y la ISO sigan conectadas."; }
        finally { try { if (f != null) f.close(); if (p != null) p.close(); if (s != null) s.close(); } catch (IOException e) { } }
        final String z = m; runOnUiThread(new Runnable() { public void run() { corre = false; if (wl.isHeld()) wl.release(); getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); for (Button x : bo) x.setEnabled(true); ya.setText("Preparar la SD"); if (z != null) tx.setText(z); } });
    }
    public void di(final String t) { runOnUiThread(new Runnable() { public void run() { tx.setText(corre ? t + (t.startsWith("Cop") || t.startsWith("Comp") ? "\nDeja la app abierta; tarda varios minutos." : "") : t); } }); }
    public void avance(final int m) { if (m == ult) return; ult = m; runOnUiThread(new Runnable() { public void run() { ba.setProgress(m); } }); } int ult = -1;
    public boolean cancelado() { return cancela; }
    @Override public void onBackPressed() { if (corre) Toast.makeText(this, "Está copiando. Pulsa Cancelar si quieres parar.", Toast.LENGTH_LONG).show(); else super.onBackPressed(); }
}
