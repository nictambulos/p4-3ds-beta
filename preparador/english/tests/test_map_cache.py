"""Exercise the map snapshot against simulated game memory on Linux."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]


@unittest.skipUnless(shutil.which("cc") and __import__("sys").platform.startswith("linux"),
                     "requires a Linux C compiler")
class MapCacheTest(unittest.TestCase):
    def test_invalidation(self):
        source = (ROOT / "modulos/abajo/b.c").read_text()
        cache = source[source.index("typedef struct {\n  u32 cells[1536]"):
                       source.index("static NI void mapa(int entera)")]
        harness = r"""
#define _GNU_SOURCE
#include <assert.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
typedef unsigned int u32;
typedef unsigned short u16;
#define NI __attribute__((noinline))
#define I(a) (*(volatile int*)(unsigned long)(a))
#define CAMPO 0x7d2510
#define EST ((int*)0x940cd4)
static struct { void *mapcache; } work;
#define W (&work)
static void *pide(unsigned long n) { return malloc(n); }
static void copia(void *a,const void *b,unsigned long n) { memcpy(a,b,n); }
""" + cache + r"""
int main(void) {
    void *p=mmap((void*)0x700000,0x300000,PROT_READ|PROT_WRITE,
                 MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
    assert(p!=(void*)-1);
    I(0x764658)=0x900000;
    assert(!mapa_igual(1)); assert(mapa_igual(0));
    I(CAMPO+0x54)=42; assert(!mapa_igual(0)); assert(mapa_igual(0));
    I(0x900000)=1; assert(!mapa_igual(0)); assert(mapa_igual(0));
    I(0x7e80a0)=1; assert(!mapa_igual(0)); assert(mapa_igual(0));
    I(0x7e80a0+0x150)=123; assert(!mapa_igual(0));
    *(u16*)(CAMPO+0x46)=42; assert(!mapa_igual(0));
    EST[3]++; assert(!mapa_igual(0));
    EST[4]++; assert(!mapa_igual(0));
    EST[5]++; assert(!mapa_igual(0));
    I(0x764658)=0; assert(!mapa_igual(0)); assert(mapa_igual(0));
    assert(!mapa_igual(1)); free(work.mapcache); munmap(p,0x300000);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            c = pathlib.Path(tmp) / "test.c"
            exe = pathlib.Path(tmp) / "test"
            c.write_text(harness)
            subprocess.run(["cc", "-std=c11", "-O2", str(c), "-o", str(exe)], check=True)
            subprocess.run([str(exe)], check=True)
