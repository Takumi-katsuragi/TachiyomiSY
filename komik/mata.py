import pathlib

p = pathlib.Path("presentation-core/src/main/java/tachiyomi/presentation/core/components/material/PullRefresh.kt")
s = p.read_text()
cari = "                                if (sibuk) {\n"
assert cari in s, "Titik pasang mata hilang"
s = s.replace(cari, "                                if (diam) {\n                                    mata(q, waktu, alfa)\n                                } else if (sibuk) {\n", 1)
s += '''
private fun androidx.compose.ui.graphics.drawscope.DrawScope.mata(q: Float, waktu: Float, alfa: Float) {
    val warna = Color(0xFFFF9D2E)
    val jenis = (waktu / 2.2f).toInt() % 7
    val lirik = sin(waktu * 1.8f) * 2.5f
    val x = q + lirik
    fun garis(x1: Float, y1: Float, x2: Float, y2: Float) =
        drawLine(warna, Offset(x1, y1), Offset(x2, y2), 3f, StrokeCap.Round, alpha = alfa)
    fun lengkung(mulai: Float, y: Float) =
        drawArc(warna, mulai, 160f, false, Offset(x - 5f, y), Size(10f, 10f), alfa, Stroke(3f, cap = StrokeCap.Round))
    fun bulat(r: Float) {
        drawCircle(warna, r, Offset(x, 64f), alpha = alfa)
        drawCircle(Color.White, r * 0.3f, Offset(x + r * 0.3f, 64f - r * 0.3f), alpha = alfa)
    }
    val kedip = waktu % 2.2f < 0.12f
    when {
        kedip -> garis(x - 5f, 65f, x + 5f, 65f)
        jenis == 1 -> lengkung(190f, 62f)
        jenis == 2 -> {
            val merah = Color(0xFFFF4F7B)
            drawCircle(merah, 3.5f, Offset(x - 3f, 62f), alpha = alfa)
            drawCircle(merah, 3.5f, Offset(x + 3f, 62f), alpha = alfa)
            drawPath(Path().apply { moveTo(x - 6.3f, 63.5f); lineTo(x, 71f); lineTo(x + 6.3f, 63.5f); close() }, merah, alpha = alfa)
        }
        jenis == 3 -> bulat(7f)
        jenis == 4 -> {
            val arah = if (q < 50f) 1f else -1f
            garis(x - 4f * arah, 60f, x + 4f * arah, 64f)
            garis(x + 4f * arah, 64f, x - 4f * arah, 68f)
        }
        jenis == 5 -> if (q < 50f) bulat(5f) else lengkung(190f, 62f)
        jenis == 6 -> {
            lengkung(10f, 58f)
            garis(x - 6f, 62f, x + 6f, 62f)
        }
        else -> bulat(5f)
    }
}
'''
p.write_text(s)
