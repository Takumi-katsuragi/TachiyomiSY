import pathlib

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file}"
    p.write_text(s.replace(cari, ganti, 1))

kt = '''package komik

import android.content.Context
import java.time.LocalDate
import java.time.LocalTime

object Komik {
    private var bab = -1L
    private var terakhir = 0L

    private fun data(c: Context) = c.getSharedPreferences("komik", Context.MODE_PRIVATE)

    fun halaman(c: Context, id: Long, index: Int, total: Int, dobel: Boolean) {
        if (id < 0 || total <= 0) return
        val d = data(c)
        val e = d.edit()
        val kini = System.currentTimeMillis()
        val jeda = if (bab == id) kini - terakhir else 0L
        bab = id
        terakhir = kini
        val tambah = if (jeda in 0..120_000) jeda else 0L
        val waktu = d.getLong("t$id", 0) + tambah
        val dilihat = HashSet(d.getStringSet("p$id", emptySet()).orEmpty())
        dilihat.add(index.toString())
        if (dobel && index + 1 < total) dilihat.add((index + 1).toString())
        val hari = LocalDate.now().toString()
        e.putLong("t$id", waktu)
        e.putStringSet("p$id", dilihat)
        e.putLong("waktu", d.getLong("waktu", 0) + tambah)
        e.putStringSet("hari", HashSet(d.getStringSet("hari", emptySet()).orEmpty()).apply { add(hari) })
        val selesai = HashSet(d.getStringSet("selesai", emptySet()).orEmpty())
        val cukup = dilihat.size * 10 >= total * 9 && waktu >= (total - 1) * 3000L
        if (cukup && selesai.add(id.toString())) {
            e.putStringSet("selesai", selesai)
            e.putInt("h_$hari", d.getInt("h_$hari", 0) + 1)
            if (LocalTime.now().hour < 4) e.putInt("malam", d.getInt("malam", 0) + 1)
        }
        e.apply()
    }

    fun judul(c: Context): String {
        val exp = data(c).getStringSet("selesai", emptySet()).orEmpty().size * 10
        return "Level ${exp / 100 + 1} • ${exp % 100}/100 EXP"
    }

    fun rincian(c: Context): String {
        val d = data(c)
        val bab = d.getStringSet("selesai", emptySet()).orEmpty().size
        val menit = d.getLong("waktu", 0) / 60_000
        val hari = d.getStringSet("hari", emptySet()).orEmpty().size
        return "$bab chapter • $menit menit • $hari hari baca"
    }
}
'''
pathlib.Path("app/src/main/java/komik").mkdir(parents=True, exist_ok=True)
pathlib.Path("app/src/main/java/komik/Komik.kt").write_text(kt)

ubah("app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt",
     "if (incognitoMode || page.status is Page.State.Error) return\n",
     "if (incognitoMode || page.status is Page.State.Error) return\n"
     "        komik.Komik.halaman(context, readerChapter.chapter.id ?: -1L, pageIndex, readerChapter.pages?.size ?: 0, hasExtraPage)\n")

ubah("app/src/main/java/eu/kanade/presentation/more/MoreScreen.kt",
     "            item {\n                SwitchPreferenceWidget(",
     "            item {\n"
     "                val c = androidx.compose.ui.platform.LocalContext.current\n"
     "                TextPreferenceWidget(title = komik.Komik.judul(c), subtitle = komik.Komik.rincian(c))\n"
     "            }\n"
     "            item {\n                SwitchPreferenceWidget(")

with open("app/build.gradle.kts", "a") as f:
    f.write('\nandroid {\n    signingConfigs {\n        getByName("debug") {\n            storeFile = rootProject.file("komik/debug.keystore")\n        }\n    }\n}\n')
