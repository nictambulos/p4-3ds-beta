package com.nictambulos.p4sd;
import android.content.*; import android.database.Cursor; import android.net.Uri; import android.os.ParcelFileDescriptor; import android.provider.DocumentsContract; import android.provider.DocumentsContract.Document; import android.system.*;
import java.io.*;
/** 3ds/Persona4Port de la SD, por el selector de carpetas de Android (no hace falta permiso de almacenamiento). */
class SdSaf implements Nucleo.Disco {
    static final String BIN = "application/octet-stream"; final ContentResolver r; final Uri arbol; final Uri dir;
    SdSaf(ContentResolver r, Uri arbol) throws IOException {
        this.r = r; this.arbol = arbol; Uri u = DocumentsContract.buildDocumentUriUsingTree(arbol, DocumentsContract.getTreeDocumentId(arbol)); String n = nombreDe(u);
        if (n != null && n.equalsIgnoreCase("Persona4Port")) dir = u; else dir = sub(n != null && n.equalsIgnoreCase("3ds") ? u : sub(u, "3ds"), "Persona4Port");
    }
    String nombreDe(Uri u) { Cursor c = r.query(u, new String[]{Document.COLUMN_DISPLAY_NAME}, null, null, null); try { return c != null && c.moveToFirst() ? c.getString(0) : null; } finally { if (c != null) c.close(); } }
    /** Busca un hijo por nombre (la SD no distingue mayusculas). t[0] = tamano. */
    Uri hijo(Uri d, String n, long[] t) throws IOException {
        Uri q = DocumentsContract.buildChildDocumentsUriUsingTree(arbol, DocumentsContract.getDocumentId(d)); Cursor c = null;
        try { c = r.query(q, new String[]{Document.COLUMN_DOCUMENT_ID, Document.COLUMN_DISPLAY_NAME, Document.COLUMN_SIZE}, null, null, null); if (c == null) throw new Nucleo.Fallo("No puedo leer la SD. ¿Se soltó el lector?");
            while (c.moveToNext()) if (n.equalsIgnoreCase(c.getString(1))) { if (t != null) t[0] = c.getLong(2); return DocumentsContract.buildDocumentUriUsingTree(arbol, c.getString(0)); } return null;
        } catch (RuntimeException e) { throw new Nucleo.Fallo("No puedo leer la SD. ¿Se soltó el lector?"); } finally { if (c != null) c.close(); }
    }
    Uri nuevo(Uri d, String mime, String n) throws IOException {
        Uri u; try { u = DocumentsContract.createDocument(r, d, mime, n); } catch (RuntimeException e) { u = null; }
        if (u == null) throw new Nucleo.Fallo("No puedo escribir en esa carpeta. ¿La SD está bloqueada?"); return u;
    }
    Uri sub(Uri d, String n) throws IOException { Uri u = hijo(d, n, null); return u != null ? u : nuevo(d, Document.MIME_TYPE_DIR, n); }
    public long tam(String n) throws IOException { long[] t = {0}; return hijo(dir, n, t) == null ? -1 : t[0]; }
    public InputStream lee(String n) throws IOException { Uri u = hijo(dir, n, null); if (u == null) throw new FileNotFoundException(n); return new ParcelFileDescriptor.AutoCloseInputStream(r.openFileDescriptor(u, "r")); }
    public OutputStream escribe(String n) throws IOException { borra(n); return new ParcelFileDescriptor.AutoCloseOutputStream(r.openFileDescriptor(nuevo(dir, BIN, n), "w")); }
    public void borra(String n) throws IOException { Uri u = hijo(dir, n, null); if (u != null) DocumentsContract.deleteDocument(r, u); }
    public void nombra(String de, String a) throws IOException {
        Uri u = hijo(dir, de, null); if (u == null) throw new FileNotFoundException(de); borra(a); DocumentsContract.renameDocument(r, u, a);
        if (hijo(dir, a, null) == null) throw new Nucleo.Fallo("No pude poner el nombre " + a + " en la SD.");
    }
    public long libre() { try { ParcelFileDescriptor p = r.openFileDescriptor(dir, "r"); try { StructStatVfs s = Os.fstatvfs(p.getFileDescriptor()); return s.f_bavail * s.f_frsize; } finally { p.close(); } } catch (Exception e) { return -1; } }
}
