package com.nictambulos.p4sd;
// Saca de la ISO de PS2 los cuatro .CVM, los comprueba y parchea el .3dsx. Sin nada de Android: asi se prueba tambien en el PC.
import java.io.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.util.Arrays;
import java.util.zip.CRC32;

public class Nucleo {
    /** Carpeta de destino (3ds/Persona4Port de la SD). */
    public interface Disco {
        long tam(String n) throws IOException;               // -1 si no existe
        InputStream lee(String n) throws IOException;
        OutputStream escribe(String n) throws IOException;   // crea o vacia
        void borra(String n) throws IOException;
        void nombra(String de, String a) throws IOException; // sustituye si existe
        long libre();                                        // -1 si no se sabe
    }
    public interface Aviso { void di(String t); void avance(int milesimas); boolean cancelado(); }
    public static class Fallo extends IOException { public Fallo(String t) { super(t); } }

    static final String[] N = {"DATA.CVM", "BTL.CVM", "BGM.CVM", "ENV.CVM"};
    static final long[] BIEN = {3001540608L, 321630208L, 248064000L, 26005504L};
    static final String PROG = "Persona4Port.3dsx";
    final Disco d; final Aviso av; final byte[] parche;      // parche: BASE_N BASE_C FIN_N FIN_C + operaciones
    long hecho, total; final byte[] buf = new byte[1 << 20];
    final long[] pos = new long[4], tam = new long[4]; long idPos, idTam;

    public Nucleo(Disco d, Aviso av, byte[] parche) { this.d = d; this.av = av; this.parche = parche; }
    static long l4(byte[] b, int i) { return (b[i] & 255L) | (b[i + 1] & 255L) << 8 | (b[i + 2] & 255L) << 16 | (b[i + 3] & 255L) << 24; }
    static byte[] trozo(FileChannel f, long p, int n) throws IOException {
        ByteBuffer b = ByteBuffer.allocate(n); while (b.hasRemaining()) { int k = f.read(b, p + b.position()); if (k <= 0) return null; } return b.array();
    }
    static String nombre(byte[] b, int i, int n) throws IOException { String s = new String(b, i, n, "ISO-8859-1"); int k = s.indexOf(';'); return (k < 0 ? s : s.substring(0, k)).toUpperCase(java.util.Locale.ROOT); }

    void carpeta(FileChannel f, long lba, long t, int h) throws IOException {
        if (h > 6 || t <= 0 || t > (4 << 20)) return; byte[] b = trozo(f, lba * 2048, (int) t); if (b == null) return;
        for (int i = 0; i + 34 <= b.length; ) {
            int L = b[i] & 255; if (L == 0) { i = (i / 2048 + 1) * 2048; continue; }
            int nl = b[i + 32] & 255; if (L < 34 || i + L > b.length || 33 + nl > L) break;
            long p = l4(b, i + 2), z = l4(b, i + 10);
            if ((b[i + 25] & 2) != 0) { if (!(nl == 1 && b[i + 33] < 2)) carpeta(f, p, z, h + 1); }
            else { String s = nombre(b, i + 33, nl); for (int k = 0; k < 4; k++) if (s.equals(N[k]) && tam[k] == 0) { pos[k] = p * 2048; tam[k] = z; } if (s.equals("SYSTEM.CNF")) { idPos = p * 2048; idTam = z; } }
            i += L;
        }
    }
    void mira() throws IOException { if (av.cancelado()) throw new Fallo("Cancelado. Puedes volver a empezar cuando quieras."); }
    void paso(long n) { hecho += n; if (total > 0) av.avance((int) (hecho * 1000 / total)); }

    // Check existing data against the ISO, including equal-size corrupted files.
    boolean coincide(FileChannel f, int k) throws IOException {
        CRC32 a = new CRC32(), b = new CRC32();
        long p = pos[k], q = tam[k];
        InputStream in = d.lee(N[k]);
        try {
            DataInputStream data = new DataInputStream(in);
            while (q > 0) {
                mira(); ByteBuffer bb = ByteBuffer.wrap(buf, 0, (int) Math.min(q, buf.length));
                int r = f.read(bb, p); if (r <= 0) throw new Fallo("La ISO está cortada.");
                a.update(buf, 0, r); data.readFully(buf, 0, r); b.update(buf, 0, r);
                p += r; q -= r; paso(2L * r);
            }
        } finally { in.close(); }
        return a.getValue() == b.getValue();
    }

    void copia(FileChannel f, int k) throws IOException {
        String n = N[k], t = n + ".tmp"; boolean ok = false;
        try {
            av.di("Copiando " + n + "…"); CRC32 a = new CRC32(), b = new CRC32(); long p = pos[k], q = tam[k];
            OutputStream o = d.escribe(t);
            try {
                while (q > 0) {
                    mira(); ByteBuffer bb = ByteBuffer.wrap(buf, 0, (int) Math.min(q, buf.length)); int r = f.read(bb, p); if (r <= 0) throw new Fallo("La ISO está cortada o dañada (se acabó en " + n + ").");
                    a.update(buf, 0, r); try { o.write(buf, 0, r); } catch (IOException e) { throw new Fallo("Fallo al escribir " + n + ". ¿SD llena, suelta o dañada?"); } p += r; q -= r; paso(r);
                }
                o.flush(); if (o instanceof FileOutputStream) try { ((FileOutputStream) o).getFD().sync(); } catch (IOException e) { throw new Fallo("Fallo al terminar de escribir " + n + "."); }
            } finally { o.close(); }
            av.di("Comprobando " + n + "…"); InputStream i = d.lee(t); long m = 0;
            try { int r; while ((r = i.read(buf)) > 0) { mira(); b.update(buf, 0, r); m += r; paso(r); } } finally { i.close(); }
            if (m != tam[k] || a.getValue() != b.getValue()) throw new Fallo(n + " no quedó bien grabado. Prueba otra vez o con otra SD.");
            d.nombra(t, n); if (d.tam(n) != tam[k]) throw new Fallo("No pude poner el nombre final a " + n + "."); ok = true;
        } finally { if (!ok) try { d.borra(t); } catch (IOException e) { } }
    }
    static byte[] todo(InputStream i) throws IOException { try { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[65536]; int r; while ((r = i.read(b)) > 0) { o.write(b, 0, r); if (o.size() > (64 << 20)) return new byte[0]; } return o.toByteArray(); } finally { i.close(); } }
    static long crc(byte[] b) { CRC32 c = new CRC32(); c.update(b); return c.getValue(); }
    void graba(String n, byte[] b) throws IOException {
        String t = "Persona4Port.tmp"; OutputStream o = d.escribe(t); try { o.write(b); o.flush(); } finally { o.close(); }
        if (!Arrays.equals(todo(d.lee(t)), b)) { d.borra(t); throw new Fallo("El programa no quedó bien grabado en la SD."); } d.nombra(t, n);
    }
    /** 1 puesto, 0 falta, -1 no es el que toca. */
    int programa(InputStream suyo) throws IOException {
        boolean sd = suyo == null; if (sd && d.tam(PROG) < 0) return 0; byte[] b = todo(sd ? d.lee(PROG) : suyo); long c = crc(b);
        long bn = l4(parche, 0), bc = l4(parche, 4), fn = l4(parche, 8), fc = l4(parche, 12);
        if (b.length == fn && (c == fc || c == 0x440b6e11L)) { if (!sd) graba(PROG, b); return 1; }
        if (sd && (b.length != bn || c != bc) && d.tam("Persona4Port_original.bak") == bn) {    // hay una versión anterior: se parte de la copia original
            byte[] o0 = todo(d.lee("Persona4Port_original.bak")); if (crc(o0) == bc) { b = o0; c = bc; sd = false; }
        }
        if (b.length != bn || c != bc) return -1;
        byte[] z = new byte[(int) fn]; int k = 16, o = 0;
        while (k < parche.length) { if (parche[k] == 0) { int q = (int) l4(parche, k + 1), m = (int) l4(parche, k + 5); System.arraycopy(b, q, z, o, m); o += m; k += 9; } else { int m = (int) l4(parche, k + 1); System.arraycopy(parche, k + 5, z, o, m); o += m; k += 5 + m; } }
        if (o != fn || crc(z) != fc) return -1; if (sd) graba("Persona4Port_original.bak", b); graba(PROG, z); return 1;
    }
    /** true: todo listo. false: datos listos, falta el programa. Los errores salen como Fallo. */
    public boolean prepara(FileChannel f, InputStream suyo) throws IOException {
        hecho = total = idTam = 0; Arrays.fill(tam, 0); av.avance(0); av.di("Abriendo la ISO…");
        byte[] s = trozo(f, 16 * 2048, 2048); if (s == null || !new String(s, 1, 5, "ISO-8859-1").equals("CD001")) throw new Fallo("Ese archivo no es una ISO válida. Si es .bin, .cso, .chd, .zip o .7z, conviértelo o descomprímelo a .iso primero.");
        carpeta(f, l4(s, 158), l4(s, 166), 0);
        byte[] id = idTam > 0 && idTam <= 2048 ? trozo(f, idPos, (int) idTam) : null;
        if (id == null || !new String(id, "ISO-8859-1").contains("SLUS_217.82")) throw new Fallo("Esta ISO no es Persona 4 de PS2 americano (SLUS-21782). Con otra versión el port no funciona.");
        boolean raro = false; long falta = 0; boolean[] pone = new boolean[4];
        for (int k = 0; k < 4; k++) {
            if (tam[k] == 0) throw new Fallo("En la ISO falta " + N[k] + "."); if (pos[k] + tam[k] > f.size()) throw new Fallo("La ISO está cortada: " + N[k] + " no está entero.");
            byte[] c = trozo(f, pos[k], 4); if (c == null || !new String(c, "ISO-8859-1").equals("CVMH")) throw new Fallo(N[k] + " está dañado en la ISO.");
            if (tam[k] != BIEN[k]) raro = true; total += 2 * tam[k];
        }
        for (int k = 0; k < 4; k++) {
            pone[k] = d.tam(N[k]) != tam[k];
            if (!pone[k]) {
                av.di("Comprobando " + N[k] + "…");
                if (!coincide(f, k)) { pone[k] = true; total += 2 * tam[k]; }
            }
            if (pone[k]) falta += tam[k];
        }
        long l = d.libre(); if (l >= 0 && l < falta + (16 << 20)) throw new Fallo("No hay sitio en la SD: hacen falta " + ((falta >> 20) + 16) + " MB y quedan " + (l >> 20) + " MB.");
        for (int k = 0; k < 4; k++) if (pone[k]) copia(f, k);
        int r = programa(suyo); av.avance(1000); String x = raro ? "\n\nAviso: algún archivo no mide lo mismo que el mío; puede que tu ISO esté modificada." : "";
        if (r == 1) { av.di("LISTO: todo está en su sitio. Expulsa la SD desde los ajustes del móvil y abre Persona4Port en la 3DS." + x); return true; }
        av.di("Los datos del juego están listos. " + (r < 0 ? "Pero ese Persona4Port.3dsx no es el que usa esta app; no lo he tocado." : "FALTA el programa Persona4Port.3dsx: no sale de la ISO y no se puede incluir aquí. Sin él no se puede jugar.") + x); return false;
    }
}
