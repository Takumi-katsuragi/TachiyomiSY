import pathlib, re

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    p.write_text(s.replace(cari, ganti))

K = "app/src/main/java/komik/"

kt = '''package komik

import android.app.Activity
import android.content.Context
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.widget.FrameLayout
import android.widget.TextView
import java.lang.ref.WeakReference
import java.time.LocalDate
import java.time.LocalTime

object Rekam {
    var layar = WeakReference<Activity>(null)
    private var lalu = 0L
    private var kunci = listOf<String>()

    fun mulai() {
        kunci = emptyList()
        lalu = 0L
    }

    fun lanjut() {
        if (kunci.isNotEmpty()) lalu = System.currentTimeMillis()
    }

    fun jeda(c: Context) {
        val n = System.currentTimeMillis() - lalu
        val ada = lalu > 0
        lalu = 0L
        if (!ada || n !in 0..300_000) return
        val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
        val e = d.edit()
        val hari = LocalDate.now()
        val t = hari.year
        val semua = listOf("m_$hari", "w_$t", "j_$t|${LocalTime.now().hour}") +
            kunci.map { it.substringBefore("|") + "_" + t + "|" + it.substringAfter("|") }
        for (k in semua) e.putLong(k, d.getLong(k, 0) + n)
        e.apply()
    }

    fun badge(c: Context) = daftar(c).map { j -> j.target.count { j.nilai >= it } }

    fun catat(c: Context, sumber: String?, genre: List<String>, awal: Int, lama: List<Int>) {
        val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
        jeda(c)
        lalu = System.currentTimeMillis()
        val nama = mapOf("fantasi" to "Fantasy", "komedi" to "Comedy", "aksi" to "Action", "romantis" to "Romance", "petualangan" to "Adventure")
        kunci = listOfNotNull(sumber?.let { "s|$it" }) + genre.map { g ->
            val k = g.trim().lowercase()
            "g|" + (nama[k] ?: k.replaceFirstChar { it.uppercase() })
        }.distinct()
        val e = d.edit()
        val t = LocalDate.now().year
        fun tambah(k: String, n: Long) { e.putLong(k, d.getLong(k, 0) + n) }
        val akhir = jumlahSelesai(c)
        if (akhir > awal) tambah("c_$t", 1)
        e.apply()
        val pesan = mutableListOf<String>()
        if (akhir / 10 > awal / 10) pesan.add("⬆ Naik ke level ${akhir / 10 + 1}! +100 poin")
        daftar(c).forEachIndexed { i, j ->
            val n = j.target.count { j.nilai >= it }
            if (n > lama[i]) pesan.add("🏅 Badge baru: ${j.judul} ${j.target[n - 1]}")
        }
        if (pesan.isNotEmpty()) tampil(pesan.joinToString("\\n"))
    }

    private fun tampil(teks: String) {
        val a = layar.get() ?: return
        a.runOnUiThread {
            val dp = a.resources.displayMetrics.density
            val v = TextView(a)
            v.text = teks
            v.textSize = 16f
            v.setTextColor(0xFFF3E6C4.toInt())
            v.gravity = Gravity.CENTER
            v.setPadding((16 * dp).toInt(), (14 * dp).toInt(), (16 * dp).toInt(), (14 * dp).toInt())
            v.background = GradientDrawable().apply {
                setColor(0xF21D1428.toInt())
                cornerRadius = 14 * dp
                setStroke((2 * dp).toInt(), 0xFFE0B64F.toInt())
            }
            val p = FrameLayout.LayoutParams(-1, -2, Gravity.TOP)
            p.setMargins((12 * dp).toInt(), (40 * dp).toInt(), (12 * dp).toInt(), 0)
            a.addContentView(v, p)
            v.translationY = -200 * dp
            v.animate().translationY(0f).setDuration(300).start()
            val pergi = Runnable {
                v.animate().translationY(-200 * dp).setDuration(300)
                    .withEndAction { (v.parent as? android.view.ViewGroup)?.removeView(v) }.start()
            }
            v.setOnClickListener { pergi.run() }
            v.postDelayed(pergi, 3000)
        }
    }
}
'''
pathlib.Path(K + "Rekam.kt").write_text(kt)

kt = '''package komik

import android.content.Context
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import java.time.LocalDate

private fun urut(c: Context, awalan: String) =
    c.getSharedPreferences("komik", Context.MODE_PRIVATE).all
        .filterKeys { it.startsWith(awalan) }
        .map { it.key.removePrefix(awalan) to (it.value as Long) }
        .sortedByDescending { it.second }

private fun durasi(ms: Long) = if (ms < 60_000) "${ms / 1000} detik" else "${ms / 60_000} menit ${ms / 1000 % 60} detik"

@Composable
fun Statistik() {
    val c = LocalContext.current
    val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
    val t = LocalDate.now().year
    var wrapped by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp)) {
        Text("Menit baca 7 hari", color = EMAS)
        val data = (6 downTo 0).map { LocalDate.now().minusDays(it.toLong()) }
            .map { it to d.getLong("m_$it", 0) / 60_000 }
        val puncak = maxOf(data.maxOf { it.second }, 1L)
        Row(Modifier.fillMaxWidth().height(110.dp), verticalAlignment = Alignment.Bottom) {
            for ((hari, menit) in data) {
                Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("$menit", fontSize = 11.sp)
                    Box(Modifier.width(22.dp).height((70f * menit / puncak + 2).dp).background(EMAS))
                    Text("${hari.dayOfMonth}", fontSize = 11.sp)
                }
            }
        }
        Text("Sumber favorit", color = EMAS)
        for ((n, ms) in urut(c, "s_$t|").take(3)) Text("$n • ${durasi(ms)}")
        Text("Genre favorit", color = EMAS)
        for ((n, ms) in urut(c, "g_$t|").take(3)) Text("$n • ${durasi(ms)}")
        urut(c, "j_$t|").firstOrNull()?.let { Text("Jam favorit: ${it.first}.00", color = EMAS) }
        val desember = LocalDate.now().monthValue == 12
        Button({ wrapped = true }, Modifier.align(Alignment.CenterHorizontally)) {
            Text(if (desember) "Dokuten Wrapped $t" else "Intip Wrapped $t")
        }
    }
    if (wrapped) Wrapped { wrapped = false }
}

@Composable
private fun Wrapped(tutup: () -> Unit) {
    val c = LocalContext.current
    val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
    val t = LocalDate.now().year
    val jam = urut(c, "j_$t|").firstOrNull()?.first?.toInt()
    val julukan = when {
        jam == null -> "Pendatang Baru"
        jam < 5 || jam >= 22 -> "Makhluk Malam"
        jam < 10 -> "Pembaca Subuh"
        else -> "Kutu Komik"
    }
    val slide = listOf(
        "Tahun $t lu\\nbersama Dokuten" to "geser →",
        "Total baca" to "${d.getLong("w_$t", 0) / 60_000} menit",
        "Chapter ditamatkan" to "${d.getLong("c_$t", 0)}",
        "Sumber nomor 1" to (urut(c, "s_$t|").firstOrNull()?.first ?: "-"),
        "Genre nomor 1" to (urut(c, "g_$t|").firstOrNull()?.first ?: "-"),
        "Beruntun terpanjang" to "${daftar(c)[0].nilai} hari",
        "Julukan lu" to julukan,
    )
    val warna = listOf(0xFF3A1250, 0xFF5A1426, 0xFF123A50, 0xFF12482E, 0xFF4A3210, 0xFF501A10, 0xFF241450)
    Dialog(onDismissRequest = tutup, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        val halaman = rememberPagerState { slide.size }
        HorizontalPager(halaman, Modifier.fillMaxSize()) { i ->
            Column(
                Modifier.fillMaxSize().background(Color(warna[i])).padding(32.dp),
                verticalArrangement = Arrangement.Center,
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(slide[i].first, color = Color.White, fontSize = 22.sp, textAlign = TextAlign.Center)
                Text(slide[i].second, color = EMAS, fontSize = 40.sp, lineHeight = 48.sp, textAlign = TextAlign.Center)
                if (i == slide.lastIndex) TextButton(tutup) { Text("Tutup", color = Color.White) }
            }
        }
    }
}
'''
pathlib.Path(K + "Statistik.kt").write_text(kt)

f = K + "Profil.kt"
ubah(f, "private fun Isi(", "fun Isi(")
ubah(f, 'TextButton(tutup, Modifier.align(Alignment.Start)) { Text("← Kembali", color = EMAS) }', "Spacer(Modifier.height(36.dp))")
ubah(f, "Modifier.safeDrawingPadding().verticalScroll", "Modifier.verticalScroll")
ubah(f, 'tujuan = "banner"; pilih.launch("image/*")', 'tujuan = "banner"; tanya = true')
ubah(f, 'tujuan = "pp"; pilih.launch("image/*")', 'tujuan = "pp"; tanya = true')
ubah(f, "    val exp = jumlahSelesai(c) * 10\n    Column(", """    var tanya by remember { mutableStateOf(false) }
    val jepret = File(c.cacheDir, "jepret.jpg")
    val kamera = rememberLauncherForActivityResult(ActivityResultContracts.TakePicture()) { jadi ->
        if (jadi) {
            jepret.copyTo(File(c.filesDir, tujuan), overwrite = true)
            versi++
        }
    }
    if (tanya) {
        AlertDialog(
            onDismissRequest = { tanya = false },
            confirmButton = {
                TextButton({ tanya = false; kamera.launch(androidx.core.content.FileProvider.getUriForFile(c, c.packageName + ".provider", jepret)) }) { Text("Kamera") }
                TextButton({ tanya = false; pilih.launch("image/*") }) { Text("Galeri") }
                TextButton({ tanya = false }) { Text("Batal") }
            },
        )
    }
    val exp = jumlahSelesai(c) * 10
    Column(""")
s = pathlib.Path(f).read_text()
s, n = re.subn(r"LinearProgressIndicator\(progress.*\n", """Box(Modifier.fillMaxWidth().height(10.dp).background(Color(0xFF2A1F33))) {
            Box(Modifier.fillMaxWidth(exp % 100 / 100f).fillMaxHeight().background(EMAS))
        }
""", s)
assert n == 1
pathlib.Path(f).write_text(s)
ubah(f, "        Lencana()\n", "        Lencana()\n        Statistik()\n")

f = K + "Lencana.kt"
s = pathlib.Path(f).read_text()
s, n = re.subn(r"eu\.kanade\.presentation\.more\.settings\.widget\.TextPreferenceWidget\([\s\S]*?onPreferenceClick = \{ buka = true \},\n    \)",
               'OutlinedButton({ buka = true }) { Text("Semua badge") }', s)
assert n == 1
pathlib.Path(f).write_text(s)
ubah(f, "colorFilter = abu)", "colorFilter = abu, blendMode = BlendMode.Screen)")

f = "app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt"
s = pathlib.Path(f).read_text()
i = s.index("    Scaffold { contentPadding ->", s.index("fun MoreScreen("))
menu = [("label_recent_updates", "onClickUpdates", "!showNavUpdates"), ("label_recent_manga", "onClickHistory", "!showNavHistory"),
        ("label_download_queue", "onClickDownloadQueue", ""), ("categories", "onClickCategories", ""),
        ("label_stats", "onClickStats", ""), ("label_data_storage", "onClickDataAndStorage", ""),
        ("label_settings", "onClickSettings", ""), ("pref_category_about", "onClickAbout", "")]
baris = ""
for teks, aksi, syarat in menu:
    item = f"DropdownMenuItem(text = {{ androidx.compose.material3.Text(stringResource(MR.strings.{teks})) }}, onClick = {{ buka = false; {aksi}() }})"
    item = item.replace("DropdownMenuItem", "androidx.compose.material3.DropdownMenuItem")
    baris += f"                    if ({syarat}) {item}\n" if syarat else f"                    {item}\n"
T = "androidx.compose.material3.Text"
M = "androidx.compose.material3.DropdownMenuItem"
isi = f"""    var buka by androidx.compose.runtime.remember {{ androidx.compose.runtime.mutableStateOf(false) }}
    Scaffold {{ contentPadding ->
        androidx.compose.foundation.layout.Box(androidx.compose.ui.Modifier.padding(contentPadding)) {{
            androidx.compose.material3.Surface(color = komik.LATAR, contentColor = androidx.compose.ui.graphics.Color(0xFFF3E6C4)) {{
                komik.Isi {{}}
            }}
            androidx.compose.foundation.layout.Box(androidx.compose.ui.Modifier.align(androidx.compose.ui.Alignment.TopEnd)) {{
                androidx.compose.material3.TextButton(onClick = {{ buka = true }}) {{ {T}("⋮", style = androidx.compose.material3.MaterialTheme.typography.headlineMedium) }}
                androidx.compose.material3.DropdownMenu(expanded = buka, onDismissRequest = {{ buka = false }}) {{
                    {M}(text = {{ {T}((if (downloadedOnly) "✓ " else "") + stringResource(MR.strings.label_downloaded_only)) }}, onClick = {{ onDownloadedOnlyChange(!downloadedOnly) }})
                    {M}(text = {{ {T}((if (incognitoMode) "✓ " else "") + stringResource(MR.strings.pref_incognito_mode)) }}, onClick = {{ onIncognitoModeChange(!incognitoMode) }})
{baris}                    {M}(text = {{ {T}(stringResource(SYMR.strings.eh_batch_add)) }}, onClick = {{ buka = false; onClickBatchAdd() }})
                }}
            }}
        }}
    }}
}}
"""
s = s[:i] + isi
if "import androidx.compose.runtime.getValue\n" not in s:
    s = s.replace("import ", "import androidx.compose.runtime.getValue\nimport ", 1)
if "import androidx.compose.runtime.setValue\n" not in s:
    s = s.replace("import ", "import androidx.compose.runtime.setValue\nimport ", 1)
if "import androidx.compose.foundation.layout.padding\n" not in s:
    s = s.replace("import ", "import androidx.compose.foundation.layout.padding\nimport ", 1)
pathlib.Path(f).write_text(s)

f = "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt"
ubah(f, "        val awal = komik.jumlahSelesai(context)\n", "        val lama = komik.Rekam.badge(context)\n        val awal = komik.jumlahSelesai(context)\n")
ubah(f, "        val m = manga\n        if (m != null && komik.jumlahSelesai(context) > awal) {",
     "        viewModelScope.launch(Dispatchers.IO) { komik.Rekam.catat(context, manga?.let { sourceManager.getOrStub(it.source).name }, manga?.genre.orEmpty(), awal, lama) }\n"
     "        val m = manga\n        if (m != null && komik.jumlahSelesai(context) > awal) {")

f = "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderActivity.kt"
s = pathlib.Path(f).read_text()
s, n = re.subn(r"\n( +)super\.onCreate\(savedInstanceState\)\n", lambda m: m.group(0) + m.group(1) + "komik.Rekam.layar = java.lang.ref.WeakReference(this)\n", s, count=1)
assert n == 1
pathlib.Path(f).write_text(s)

f = "app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderActivity.kt"
s = pathlib.Path(f).read_text()
for cari, tambah in [("komik.Rekam.layar = java.lang.ref.WeakReference(this)", "komik.Rekam.mulai()"),
                     ("super.onPause()", "komik.Rekam.jeda(this)"), ("super.onResume()", "komik.Rekam.lanjut()")]:
    s, n = re.subn(r"\n( +)" + re.escape(cari) + r"\n", lambda m: m.group(0) + m.group(1) + tambah + "\n", s, count=1)
    assert n == 1, cari
pathlib.Path(f).write_text(s)
