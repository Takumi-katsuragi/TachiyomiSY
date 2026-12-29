import pathlib, shutil

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file}"
    p.write_text(s.replace(cari, ganti, 1))

kt = '''package komik

import android.content.Context
import android.graphics.BitmapFactory
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import java.io.File

val EMAS = Color(0xFFE0B64F)
val LATAR = Color(0xFF120C18)

class Barang(val id: String, val jenis: String, val nama: String, val harga: Int, val warna: Long)

val TOKO = listOf(
    Barang("perunggu", "bingkai", "Perunggu", 500, 0xFFC97B45),
    Barang("perak", "bingkai", "Perak", 1200, 0xFFC8D0DA),
    Barang("emas", "bingkai", "Emas", 2500, 0xFFFFD24A),
    Barang("sayap", "bingkai", "Sayap Malaikat", 3500, 0xFFF4F0FF),
    Barang("api", "bingkai", "Api", 5000, 0xFFFF5A1F),
    Barang("petir", "bingkai", "Petir", 5000, 0xFF4FB3FF),
    Barang("diamond", "bingkai", "Diamond", 10000, 0xFF7DF9FF),
    Barang("rebahan", "title", "Kaum Rebahan", 800, 0xFFC59BFF),
    Barang("panda", "title", "Mata Panda", 800, 0xFFC59BFF),
    Barang("spoiler", "title", "Pemburu Spoiler", 1500, 0xFFC59BFF),
    Barang("bayangan", "title", "Bayangan Malam", 1500, 0xFFC59BFF),
    Barang("sepuh", "title", "Sepuh Isekai", 3000, 0xFFC59BFF),
    Barang("iblis", "title", "Raja Iblis Baca", 3000, 0xFFC59BFF),
    Barang("merah", "nama", "Nama Merah", 600, 0xFFFF5C6C),
    Barang("ungu", "nama", "Nama Ungu", 600, 0xFFC59BFF),
    Barang("biru", "nama", "Nama Biru", 600, 0xFF63C5FF),
    Barang("galaksi", "banner", "Banner Galaksi", 2000, 0xFF5B2A8C),
    Barang("darah", "tema", "Tema Merah Iblis", 3500, 0xFFFF5C6C),
    Barang("zamrud", "tema", "Tema Zamrud", 3500, 0xFF4FD68A),
)

private fun simpan(c: Context) = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
private fun pakai(c: Context, jenis: String) = TOKO.find { it.id == simpan(c).getString("pakai_$jenis", "") }
private fun punya(c: Context) = simpan(c).getStringSet("punya", emptySet()).orEmpty()
private fun poin(c: Context) = jumlahSelesai(c) / 10 * 100 - TOKO.filter { it.id in punya(c) }.sumOf { it.harga }

fun warnaTema(c: Context) = Color(pakai(c, "tema")?.warna ?: 0xFFE0B64F)

@Composable
private fun Foto(nama: String, versi: Int, modifier: Modifier) {
    val c = LocalContext.current
    val gambar = remember(nama, versi) {
        val f = File(c.filesDir, nama)
        if (!f.exists()) null else {
            val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeFile(f.path, o)
            var kecil = 1
            while (o.outWidth / kecil > 1600 || o.outHeight / kecil > 1600) kecil *= 2
            BitmapFactory.decodeFile(f.path, BitmapFactory.Options().apply { inSampleSize = kecil })?.asImageBitmap()
        }
    }
    if (gambar == null) {
        Box(modifier.background(Color(0xFF2B1840)), Alignment.Center) { Text("ketuk", color = Color.Gray) }
    } else {
        Image(gambar, null, modifier, contentScale = ContentScale.Crop)
    }
}

@Composable
private fun Bingkai(b: Barang?) {
    val gerak by rememberInfiniteTransition(label = "b").animateFloat(
        0f, 360f, infiniteRepeatable(tween(4000, easing = LinearEasing)), label = "putar",
    )
    Canvas(Modifier.size(132.dp)) {
        val r = size.width * 0.37f
        val warna = Color(b?.warna ?: 0xFF5A4A6A)
        drawCircle(warna, r, style = Stroke(5.dp.toPx()))
        when (b?.id) {
            "emas", "diamond" -> for (i in 0 until 4) rotate(i * 90f) {
                drawCircle(if (b?.id == "emas") Color(0xFFA8303A) else Color.White, 7.dp.toPx(), Offset(center.x, center.y - r))
            }
            "api", "petir" -> rotate(gerak) {
                for (i in 0 until 16) rotate(i * 22.5f) {
                    val panjang = if (i % 2 == 0) 15.dp.toPx() else 8.dp.toPx()
                    val miring = if (b?.id == "api") 8.dp.toPx() else -5.dp.toPx()
                    drawLine(warna, Offset(center.x, center.y - r), Offset(center.x + miring, center.y - r - panjang), 3.dp.toPx())
                }
            }
            "sayap" -> for (sisi in listOf(-1f, 1f)) for (i in 0 until 4) {
                val y = center.y - r * 0.5f + i * r * 0.3f
                drawLine(warna, Offset(center.x + sisi * r, y), Offset(center.x + sisi * size.width * 0.5f, y - r * 0.45f), 4.dp.toPx())
            }
            else -> Unit
        }
    }
}

@Composable
fun Profil() {
    val c = LocalContext.current
    var buka by remember { mutableStateOf(false) }
    eu.kanade.presentation.more.settings.widget.TextPreferenceWidget(
        title = "Profil • " + Komik.judul(c),
        subtitle = Komik.rincian(c),
        onPreferenceClick = { buka = true },
    )
    if (buka) {
        Dialog(onDismissRequest = { buka = false }, properties = DialogProperties(usePlatformDefaultWidth = false)) {
            Surface(Modifier.fillMaxSize(), color = LATAR, contentColor = Color(0xFFF3E6C4)) { Isi { buka = false } }
        }
    }
}

@Composable
private fun Isi(tutup: () -> Unit) {
    val c = LocalContext.current
    var versi by remember { mutableIntStateOf(0) }
    var tujuan by remember { mutableStateOf("pp") }
    var toko by remember { mutableStateOf(false) }
    var nama by remember { mutableStateOf(simpan(c).getString("nama", "Pembaca").orEmpty()) }
    val pilih = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri: Uri? ->
        if (uri != null) {
            c.contentResolver.openInputStream(uri)?.use { masuk ->
                File(c.filesDir, tujuan).outputStream().use { masuk.copyTo(it) }
            }
            versi++
        }
    }
    val exp = jumlahSelesai(c) * 10
    Column(Modifier.safeDrawingPadding().verticalScroll(rememberScrollState()).padding(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        TextButton(tutup, Modifier.align(Alignment.Start)) { Text("← Kembali", color = EMAS) }
        key(versi) {
            val latar = Modifier.fillMaxWidth().height(130.dp).border(2.dp, EMAS).clickable { tujuan = "banner"; pilih.launch("image/*") }
            if (pakai(c, "banner") != null) {
                Box(latar.background(Brush.linearGradient(listOf(Color(0xFF120C18), Color(0xFF5B2A8C), Color(0xFF1D5F8A)))))
            } else {
                Foto("banner", versi, latar)
            }
            Box(Modifier.padding(top = 8.dp), Alignment.Center) {
                Foto("pp", versi, Modifier.size(90.dp).clip(CircleShape).clickable { tujuan = "pp"; pilih.launch("image/*") })
                Bingkai(pakai(c, "bingkai"))
            }
            Text(nama, fontSize = 22.sp, color = Color(pakai(c, "nama")?.warna ?: 0xFFFFD97A))
            Text(pakai(c, "title")?.nama ?: "Pembaca Pemula", color = Color(0xFFC59BFF))
        }
        Spacer(Modifier.height(8.dp))
        Text("Level ${exp / 100 + 1} • ${exp % 100}/100 EXP")
        LinearProgressIndicator(progress = { exp % 100 / 100f }, Modifier.fillMaxWidth().height(10.dp), color = EMAS)
        Row(Modifier.padding(top = 10.dp)) {
            val terbaik = daftar(c).map { j -> j to j.target.count { j.nilai >= it } }.sortedByDescending { it.second }.take(3)
            for ((j, n) in terbaik) {
                Gambar(j.file, 0.45f + 0.55f * maxOf(n - 1, 0) / (j.target.size - 1), n > 0)
            }
        }
        Lencana()
        Button({ toko = !toko }, colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFA8303A), contentColor = Color.White)) {
            Text("Toko • ${poin(c)} poin")
        }
        if (toko) {
            OutlinedTextField(nama, { nama = it.take(20); simpan(c).edit().putString("nama", nama).apply() }, label = { Text("Nama") })
            key(versi) {
                for (b in TOKO) {
                    val milik = b.id in punya(c)
                    val dipakai = pakai(c, b.jenis)?.id == b.id
                    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text("${b.nama} (${b.jenis})", Modifier.weight(1f), color = Color(b.warna))
                        OutlinedButton(
                            onClick = {
                                val e = simpan(c).edit()
                                if (!milik) e.putStringSet("punya", HashSet(punya(c)).apply { add(b.id) })
                                e.putString("pakai_${b.jenis}", if (dipakai) "" else b.id).apply()
                                versi++
                            },
                            enabled = milik || poin(c) >= b.harga,
                        ) { Text(if (dipakai) "Lepas" else if (milik) "Pakai" else "${b.harga}", color = EMAS) }
                    }
                }
            }
            Text("Tema baru kepasang setelah app ditutup dan dibuka lagi.", fontSize = 12.sp)
        }
    }
}
'''
pathlib.Path("app/src/main/java/komik/Profil.kt").write_text(kt)

lencana = "app/src/main/java/komik/Lencana.kt"
for x in ["private fun data", "private fun set", "private class Jenis", "private fun daftar", "private fun Gambar"]:
    ubah(lencana, x, x.replace("private ", "internal "))

ubah("app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt", "komik.Lencana()", "komik.Profil()")

tema = "app/src/main/java/eu/kanade/presentation/theme/TachiyomiTheme.kt"
ubah(tema, "    return colorScheme.getColorScheme(", "    val dasar = colorScheme.getColorScheme(")
ubah(tema, "overrideDarkSurfaceContainers = appTheme != AppTheme.MONET,\n    )\n",
     """overrideDarkSurfaceContainers = appTheme != AppTheme.MONET,
    )
    val emas = komik.warnaTema(context)
    val teks = androidx.compose.ui.graphics.Color(0xFFF3E6C4)
    val latar = androidx.compose.ui.graphics.Color(0xFF120C18)
    val kartu = androidx.compose.ui.graphics.Color(0xFF1D1428)
    return dasar.copy(
        primary = emas, onPrimary = latar, secondary = emas, onSecondary = latar,
        secondaryContainer = androidx.compose.ui.graphics.Color(0xFF4A2038), onSecondaryContainer = emas,
        background = latar, onBackground = teks, surface = latar, onSurface = teks,
        onSurfaceVariant = teks, surfaceVariant = kartu, surfaceContainerLowest = latar,
        surfaceContainerLow = kartu, surfaceContainer = kartu, surfaceContainerHigh = kartu,
        surfaceContainerHighest = kartu, outline = emas,
    )
""")

ubah("i18n/src/commonMain/moko-resources/base/strings.xml", ">TachiyomiSY</string>", ">KomikQuest</string>")

pathlib.Path("app/src/main/res/drawable-nodpi").mkdir(parents=True, exist_ok=True)
shutil.copy("app/src/main/assets/komik/chapter.png", "app/src/main/res/drawable-nodpi/komik_ikon.png")
manifes = "app/src/main/AndroidManifest.xml"
ubah(manifes, 'android:icon="@mipmap/ic_launcher"', 'android:icon="@drawable/komik_ikon"')
ubah(manifes, 'android:roundIcon="@mipmap/ic_launcher_round"', 'android:roundIcon="@drawable/komik_ikon"')
