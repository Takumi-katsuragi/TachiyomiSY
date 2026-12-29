import pathlib, shutil

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file}"
    p.write_text(s.replace(cari, ganti, 1))

pathlib.Path("app/src/main/assets/komik").mkdir(parents=True, exist_ok=True)
for awal, nama in [("71e6", "beruntun"), ("7ce3", "maraton"), ("f061", "begadang"), ("d9af", "chapter"),
                   ("9b41", "waktu"), ("93f7", "hari"), ("390f", "tamat"), ("4090", "jelajah")]:
    shutil.copy(next(pathlib.Path("komik").glob(awal + "*.png")), f"app/src/main/assets/komik/{nama}.png")

kt = '''package komik

import android.content.Context
import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import java.time.LocalDate

private fun data(c: Context) = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
private fun set(c: Context, k: String) = data(c).getStringSet(k, emptySet()).orEmpty()

fun jumlahSelesai(c: Context) = set(c, "selesai").size

fun catatGenre(c: Context, genre: List<String>) {
    val baru = HashSet(set(c, "genre")).apply { addAll(genre.map { it.trim().lowercase() }) }
    data(c).edit().putStringSet("genre", baru).apply()
}

fun catatTamat(c: Context, manga: Long, bab: List<Pair<Double, Long>>) {
    val selesai = set(c, "selesai")
    val semua = bab.groupBy { it.first }.values
    if (semua.isEmpty() || !semua.all { g -> g.any { it.second.toString() in selesai } }) return
    data(c).edit().putStringSet("tamat", HashSet(set(c, "tamat")).apply { add(manga.toString()) }).apply()
}

private fun beruntun(c: Context): Int {
    var terbaik = 0
    var kini = 0
    var lalu: LocalDate? = null
    for (h in set(c, "hari").map { LocalDate.parse(it) }.sorted()) {
        kini = if (lalu?.plusDays(1) == h) kini + 1 else 1
        terbaik = maxOf(terbaik, kini)
        lalu = h
    }
    return terbaik
}

private class Jenis(val judul: String, val file: String, val nilai: Int, val target: List<Int>)

private fun daftar(c: Context) = listOf(
    Jenis("Beruntun (hari)", "beruntun", beruntun(c), listOf(3, 7, 14, 30, 60, 100, 200, 365)),
    Jenis("Maraton (chapter sehari)", "maraton",
        data(c).all.filterKeys { it.startsWith("h_") }.values.maxOfOrNull { it as Int } ?: 0,
        listOf(10, 20, 35, 50, 75, 100)),
    Jenis("Begadang (jam 00-04)", "begadang", data(c).getInt("malam", 0), listOf(1, 10, 30, 75, 150, 300)),
    Jenis("Chapter dibaca", "chapter", jumlahSelesai(c), listOf(10, 100, 300, 750, 1500, 3000)),
    Jenis("Total baca (jam)", "waktu", (data(c).getLong("waktu", 0) / 3_600_000).toInt(), listOf(1, 10, 30, 75, 150, 300)),
    Jenis("Hari baca", "hari", set(c, "hari").size, listOf(3, 14, 30, 75, 150, 365)),
    Jenis("Manga tamat", "tamat", set(c, "tamat").size, listOf(1, 5, 15, 30, 60, 100)),
    Jenis("Penjelajah (genre)", "jelajah", set(c, "genre").size, listOf(3, 7, 12)),
)

@Composable
private fun Gambar(nama: String, besar: Float, buka: Boolean) {
    val c = LocalContext.current
    val img = remember(nama) {
        c.assets.open("komik/$nama.png").use {
            BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = 4 })!!.asImageBitmap()
        }
    }
    val abu = if (buka) null else ColorFilter.colorMatrix(ColorMatrix().apply { setToSaturation(0f) })
    Canvas(Modifier.size(104.dp)) {
        val w = size.width
        val titik = listOf(266 to 404, 524 to 258, 627 to 297, 732 to 258, 989 to 404,
            989 to 818, 722 to 968, 627 to 910, 532 to 968, 266 to 818)
        val segi = Path().apply {
            titik.forEachIndexed { i, (x, y) ->
                if (i == 0) moveTo(x * w / 1254, y * w / 1254) else lineTo(x * w / 1254, y * w / 1254)
            }
            close()
        }
        val bulat = Path().apply { addOval(Rect(w * 0.22f, w * 0.2f, w * 0.78f, w * 0.76f)) }
        val ukuran = IntSize(w.toInt(), w.toInt())
        val alfa = if (buka) 1f else 0.35f
        drawImage(img, dstSize = ukuran, alpha = alfa, colorFilter = abu)
        if (besar < 1f) {
            clipPath(segi) {
                drawRect(Color(0xFF140C18))
                scale(besar, Offset(w / 2, w * 0.72f)) {
                    clipPath(bulat) { drawImage(img, dstSize = ukuran, alpha = alfa, colorFilter = abu) }
                }
            }
        }
    }
}

@Composable
fun Lencana() {
    val c = LocalContext.current
    var buka by remember { mutableStateOf(false) }
    eu.kanade.presentation.more.settings.widget.TextPreferenceWidget(
        title = Komik.judul(c),
        subtitle = Komik.rincian(c) + " • ketuk buat lihat badge",
        onPreferenceClick = { buka = true },
    )
    if (!buka) return
    Dialog(onDismissRequest = { buka = false }, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = Color.Black, contentColor = Color.White) {
            val semua = remember { daftar(c) }
            LazyColumn(Modifier.safeDrawingPadding().padding(12.dp)) {
                item { TextButton(onClick = { buka = false }) { Text("← Kembali") } }
                items(semua.size) { n ->
                    val j = semua[n]
                    Text("${j.judul}: ${j.nilai}", style = MaterialTheme.typography.titleMedium)
                    LazyRow(Modifier.padding(bottom = 16.dp)) {
                        items(j.target.size) { i ->
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                Gambar(j.file, 0.45f + 0.55f * i / (j.target.size - 1), j.nilai >= j.target[i])
                                Text("${j.target[i]}")
                            }
                        }
                    }
                }
            }
        }
    }
}
'''
pathlib.Path("app/src/main/java/komik/Lencana.kt").write_text(kt)

ubah("app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt",
     "TextPreferenceWidget(title = komik.Komik.judul(c), subtitle = komik.Komik.rincian(c))",
     "komik.Lencana()")

vm = "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt"
baris = "        komik.Komik.halaman(context, readerChapter.chapter.id ?: -1L, pageIndex, readerChapter.pages?.size ?: 0, hasExtraPage)\n"
ubah(vm, baris,
     "        val awal = komik.jumlahSelesai(context)\n" + baris +
     """        val m = manga
        if (m != null && komik.jumlahSelesai(context) > awal) {
            komik.catatGenre(context, m.genre.orEmpty())
            if (m.status == 2L) {
                viewModelScope.launchNonCancellable {
                    val bab = getUnfilteredChapterList()
                        .map { (if (it.chapterNumber < 0) -it.id.toDouble() else it.chapterNumber) to it.id }
                    komik.catatTamat(context, m.id, bab)
                }
            }
        }
""")
