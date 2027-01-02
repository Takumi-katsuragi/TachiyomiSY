import pathlib

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    p.write_text(s.replace(cari, ganti, 1))

f = "app/src/main/java/komik/Statistik.kt"
ubah(f, "private fun Wrapped(tutup: () -> Unit) {", "fun Wrapped(t: Int, tutup: () -> Unit) {")
ubah(f, '    val t = LocalDate.now().year\n    val menit = (', '    val menit = (')
ubah(f, 'Baris("Wahai Pembaca, tahun $t telah berakhir.")',
     'Baris(if (LocalDate.now().year > t) "Selamat Tahun Baru ${t + 1}!" else "Catatan tahun $t sejauh ini.")')
ubah(f, "if (wrapped) Wrapped { wrapped = false }", "if (wrapped) Wrapped(tahunWrapped) { wrapped = false }")
ubah(f, '        val desember = LocalDate.now().monthValue == 12\n',
     '        val desember = LocalDate.now().monthValue == 12\n')
ubah(f, 'Text(if (desember) "Dokuten Wrapped $t" else "Intip Wrapped $t")',
     'Text(if (desember || tahunWrapped < t) "Dokuten Wrapped $tahunWrapped" else "Intip Wrapped $t")')
ubah(f, "    var wrapped by remember { mutableStateOf(false) }\n",
     "    var wrapped by remember { mutableStateOf(false) }\n    val tahunWrapped = if (LocalDate.now().monthValue == 1) t - 1 else t\n")
p = pathlib.Path(f)
p.write_text(p.read_text() + '''
@Composable
fun TahunBaru() {
    val c = LocalContext.current
    val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
    val lalu = LocalDate.now().year - 1
    var tampil by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) {
        if (d.getLong("w_$lalu", 0) > 0 && d.getInt("wrapped_dilihat", 0) < lalu) {
            delay(2200)
            tampil = true
        }
    }
    if (tampil) {
        Wrapped(lalu) {
            d.edit().putInt("wrapped_dilihat", lalu).apply()
            tampil = false
        }
    }
}
''')

ubah("app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt",
     "            komik.Pembuka()\n", "            komik.Pembuka()\n            komik.TahunBaru()\n")
