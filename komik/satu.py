import pathlib

P = "presentation-core/src/main/java/tachiyomi/presentation/core/"

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    p.write_text(s.replace(cari, ganti, 1))

f = P + "components/material/PullRefresh.kt"
ubah(f, "internal fun Arwah(tarik: () -> Float, sibuk: Boolean, modifier: Modifier) {",
     "internal fun Arwah(tarik: () -> Float, sibuk: Boolean, modifier: Modifier, diam: Boolean = false) {")
ubah(f, "    if (!ditarik && !sibuk && ledak.value >= 1f) return\n",
     """    if (!ditarik && !sibuk && ledak.value >= 1f) return
    if (diam && arwahRefreshTampil) {
        Canvas(modifier.size(150.dp)) {}
        return
    }
    if (!diam) {
        DisposableEffect(Unit) {
            arwahRefreshTampil = true
            onDispose { arwahRefreshTampil = false }
        }
    }
""")
p = pathlib.Path(f)
p.write_text(p.read_text() + "\nprivate var arwahRefreshTampil by mutableStateOf(false)\n")
ubah(P + "screens/EmptyScreen.kt", "Arwah({ 0.1f }, false, Modifier)", "Arwah({ 0.1f }, false, Modifier, diam = true)")
