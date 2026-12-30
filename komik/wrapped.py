import pathlib

kt = '''@Composable
private fun Wrapped(tutup: () -> Unit) {
    val c = LocalContext.current
    val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
    val t = LocalDate.now().year
    val menit = (d.getLong("w_$t", 0) / 60_000).toInt()
    val bab = d.getLong("c_$t", 0).toInt()
    val jam = urut(c, "j_$t|").firstOrNull()?.first?.toInt()
    val sumber = urut(c, "s_$t|").firstOrNull()?.first ?: "-"
    val genre = urut(c, "g_$t|").firstOrNull()?.first ?: "-"
    val streak = daftar(c)[0].nilai
    val rank = if (menit >= 3000) "S" else if (menit >= 1000) "A" else if (menit >= 300) "B" else "C"
    val julukan = when {
        jam == null -> "Pendatang Baru"
        jam < 5 || jam >= 22 -> "Makhluk Malam"
        jam < 10 -> "Pembaca Subuh"
        else -> "Kutu Komik"
    }
    val slide = listOf(
        "⚠ PEMBERITAHUAN SISTEM" to listOf(Baris("Wahai Pembaca, tahun $t telah berakhir."), Baris("Membuka catatan reinkarnasi..."), Baris("[ ketuk ]")),
        "📜 LOG PERTARUNGAN" to listOf(Baris("Waktu yang dihabiskan (menit)"), Baris("", menit), Baris("Chapter yang ditaklukkan"), Baris("", bab)),
        "🗺 DUNIA ASAL" to listOf(Baris("Dungeon favorit"), Baris(sumber, besar = true), Baris("Elemen: $genre"), Baris("Jam berburu: ${jam ?: "-"}.00")),
        "✨ SKILL DIPEROLEH" to listOf(Baris("『Satu Chapter Lagi』 Lv.${bab / 10 + 1}"), Baris("『Tanpa Bolong』 Lv.$streak"), Baris("『Penguasa $genre』 Lv.${menit / 60 + 1}")),
        "👑 JULUKAN TERBUKA" to listOf(Baris("RANK $rank", besar = true), Baris(julukan, besar = true)),
        "STATUS AKHIR $t" to listOf(Baris("Rank $rank • $julukan"), Baris("$menit menit • $bab chapter"), Baris("Sumber: $sumber"), Baris("Beruntun: $streak hari"), Baris("Sampai jumpa di kehidupan berikutnya, ${t + 1}.")),
    )
    var n by remember { mutableIntStateOf(0) }
    var muncul by remember { mutableIntStateOf(0) }
    val buka = remember { Animatable(0f) }
    val kilat = remember { Animatable(0f) }
    var waktu by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(Unit) { while (true) withFrameMillis { waktu = it / 1000f } }
    LaunchedEffect(n) {
        muncul = 0
        kilat.snapTo(0.8f)
        buka.snapTo(0f)
        launch { kilat.animateTo(0f, tween(500)) }
        buka.animateTo(1f, spring(dampingRatio = 0.55f, stiffness = 300f))
        repeat(slide[n].second.size) {
            muncul++
            delay(550)
        }
    }
    val maskot = remember {
        c.assets.open("komik/ikon.png").use {
            BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = 4 })!!.asImageBitmap()
        }
    }
    val biru = Color(0xFF6FD6FF)
    Dialog(onDismissRequest = tutup, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Box(Modifier.fillMaxSize().background(Color(0xFF07050F)).clickable { if (n < slide.lastIndex) n++ else tutup() }) {
            Canvas(Modifier.fillMaxSize()) {
                for (i in 0 until 18) {
                    val u = (waktu * 0.35f + i * 0.137f) % 1f
                    val x = size.width * ((i * 0.618f) % 1f)
                    val y = size.height * (1f - u)
                    drawLine(biru.copy(alpha = 0.45f * (1f - u)), Offset(x, y), Offset(x, y + 18.dp.toPx()), 2.dp.toPx())
                }
            }
            Column(Modifier.fillMaxSize().padding(24.dp), Arrangement.Center, Alignment.CenterHorizontally) {
                Image(maskot, null, Modifier.size(150.dp).offset(y = (sin(waktu * 2.6f) * 10).dp).clip(CircleShape))
                Spacer(Modifier.height(16.dp))
                Column(
                    Modifier.fillMaxWidth().graphicsLayer { scaleY = buka.value }
                        .background(Color(0xAA14325A)).border(2.dp, biru).padding(18.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text(slide[n].first, color = EMAS, fontSize = 14.sp, letterSpacing = 2.sp)
                    Spacer(Modifier.height(10.dp).fillMaxWidth())
                    slide[n].second.forEachIndexed { i, b ->
                        key(n, i) {
                            AnimatedVisibility(i < muncul, enter = slideInHorizontally { -it } + fadeIn()) {
                                val angka by animateIntAsState(if (i < muncul) b.angka ?: 0 else 0, tween(1200), label = "a")
                                val besar = b.besar || b.angka != null
                                Text(
                                    if (b.angka != null) "$angka" else b.teks,
                                    color = if (besar) Color(0xFFFFD97A) else Color(0xFFDFF4FF),
                                    fontSize = if (besar) 34.sp else 16.sp,
                                    lineHeight = if (besar) 42.sp else 24.sp,
                                    textAlign = TextAlign.Center,
                                    modifier = Modifier.padding(vertical = 4.dp),
                                )
                            }
                        }
                    }
                }
            }
            Box(Modifier.fillMaxSize().graphicsLayer { alpha = kilat.value }.background(Color.White))
        }
    }
}

private class Baris(val teks: String, val angka: Int? = null, val besar: Boolean = false)
'''

p = pathlib.Path("app/src/main/java/komik/Statistik.kt")
s = p.read_text()
i = s.index("@Composable\nprivate fun Wrapped(")
s = s[:i] + kt
impor = ["android.graphics.BitmapFactory", "androidx.compose.animation.AnimatedVisibility", "androidx.compose.animation.fadeIn",
    "androidx.compose.animation.slideInHorizontally", "androidx.compose.animation.core.*", "androidx.compose.foundation.Canvas",
    "androidx.compose.foundation.Image", "androidx.compose.foundation.border", "androidx.compose.foundation.clickable",
    "androidx.compose.foundation.shape.CircleShape", "androidx.compose.ui.draw.clip", "androidx.compose.ui.geometry.Offset",
    "androidx.compose.ui.graphics.asImageBitmap", "androidx.compose.ui.graphics.graphicsLayer",
    "kotlinx.coroutines.delay", "kotlinx.coroutines.launch", "kotlin.math.sin"]
s = s.replace("import ", "".join(f"import {x}\n" for x in impor) + "import ", 1)
p.write_text(s)

arwah = '''
@Composable
private fun Arwah(tarik: () -> Float, sibuk: Boolean, modifier: Modifier) {
    val ledak = remember { Animatable(1f) }
    var pernah by remember { mutableStateOf(false) }
    LaunchedEffect(sibuk) {
        if (sibuk) {
            pernah = true
        } else if (pernah) {
            pernah = false
            ledak.snapTo(0f)
            ledak.animateTo(1f, tween(700))
        }
    }
    val ditarik by remember { derivedStateOf { tarik() > 0.02f } }
    if (!ditarik && !sibuk && ledak.value >= 1f) return
    var waktu by remember { mutableFloatStateOf(0f) }
    var mulai by remember { mutableFloatStateOf(0f) }
    LaunchedEffect(sibuk) {
        withFrameMillis { mulai = it / 1000f }
        while (true) withFrameMillis { waktu = it / 1000f }
    }
    Canvas(modifier.size(150.dp)) {
        val k = size.width / 300f
        val tahan = ditarik && !sibuk
        val goyang = if (tahan) 9f else if (sibuk) 12f else 4f
        val cepat = if (tahan) 14f else if (sibuk) 10f else 4f
        fun w(a: Float, p: Float) = sin(waktu * cepat + p) * goyang * a
        fun putaran(u: Float) = (1f - cos(u * 3.1416f)) * 540f
        val u = if (sibuk) ((waktu - mulai).coerceAtLeast(0f) / 2.4f) % 1f else 0f
        val b = ledak.value
        drawCircle(Brush.radialGradient(listOf(Color(0x99B684FF), Color.Transparent), center, size.width / 2), size.width / 2)
        for (i in 0 until 10) {
            val v = (waktu * 0.8f + i * 0.1f) % 1f
            drawCircle(
                (if (i % 2 == 0) Color(0xFFFFD97A) else Color(0xFFC48BFF)).copy(alpha = 1f - v),
                5f * k * (1f - v),
                center + Offset(sin(i * 2.4f) * 70f * k, (50f - v * 140f) * k),
            )
        }
        fun hantu(sudut: Float, alfa: Float) {
            val h = if (tahan) 1f + tarik().coerceAtMost(1.5f) * 0.14f else if (b < 1f) 1f + sin(b * 18f) * 0.14f * (1f - b) else 1f + sin(waktu * 3f) * 0.025f
            translate(center.x, center.y) {
                rotate(sudut, Offset.Zero) {
                    scale(1.7f * k / h, 1.7f * k * h, Offset.Zero) {
                        translate(-50f, -58f) {
                            val api = Path().apply {
                                moveTo(50f, 92f)
                                cubicTo(20f, 92f, 16f + w(0.5f, 1f), 64f, 30f, 48f)
                                cubicTo(40f + w(0.6f, 2f), 37f, 36f + w(1f, 3f), 24f, 56f + w(1.6f, 0f), 6f + w(0.6f, 1f))
                                cubicTo(54f + w(0.5f, 4f), 24f, 70f, 24f + w(0.8f, 2f), 66f, 38f)
                                cubicTo(78f, 36f, 80f + w(0.8f, 5f), 26f, 87f + w(1.3f, 2f), 19f + w(0.9f, 3f))
                                cubicTo(94f + w(0.6f, 1f), 52f, 84f, 92f, 50f, 92f)
                            }
                            drawPath(api, Brush.verticalGradient(listOf(Color(0xFF6A2BD9), Color(0xFFC48BFF), Color(0xFFFFD97A)), 6f, 92f), alpha = alfa)
                            drawOval(Color.White, Offset(26f, 45f), Size(48f, 42f), alpha = alfa)
                            val kedip = if (waktu % 3f < 0.12f) 0.15f else 1f
                            val tinggi = (if (tahan) 6f else 4f) * kedip
                            for (q in listOf(40f, 60f)) {
                                if (sibuk) {
                                    drawArc(Color(0xFFFF9D2E), 190f, 160f, false, Offset(q - 5f, 61f), Size(10f, 10f), alfa, Stroke(3f, cap = StrokeCap.Round))
                                } else {
                                    rotate(if (q < 50f) 28f else -28f, Offset(q, 64f)) {
                                        drawOval(Color(0xFFFF9D2E), Offset(q - 6f, 64f - tinggi), Size(12f, tinggi * 2f), alpha = alfa)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        if (sibuk) {
            for (i in 3 downTo 1) hantu(putaran((u - i * 0.025f).coerceAtLeast(0f)), 0.18f)
            for (i in 0 until 3) {
                val g = putaran(u) + i * 120f
                drawArc(Color(0xFFFFD97A), g - 55f, 55f, false, center - Offset(110f * k, 110f * k), Size(220f * k, 220f * k), 1f, Stroke(4f * k, cap = StrokeCap.Round))
            }
        }
        hantu(if (sibuk) putaran(u) else 0f, 1f)
        if (b < 1f) {
            drawCircle(Color(0xFFC48BFF).copy(alpha = 1f - b), (30f + b * 115f) * k, style = Stroke(6f * k * (1f - b)))
            for (i in 0 until 12) {
                val g = i * 0.524f
                val r = (40f + b * 100f) * k
                drawCircle(Color(0xFFFFD97A).copy(alpha = 1f - b), 8f * k * (1f - b) + 2f, center + Offset(cos(g) * r, sin(g) * r))
            }
        }
    }
}
'''

p = pathlib.Path("presentation-core/src/main/java/tachiyomi/presentation/core/components/material/PullRefresh.kt")
s = p.read_text()
i = s.index("        PullToRefreshDefaults.Indicator(")
j = s.index("state = state,\n            containerColor", i)
j = s.index("        )\n", j) + len("        )\n")
s = s[:i] + "        Arwah({ state.distanceFraction }, refreshing, Modifier.align(Alignment.TopCenter).padding(indicatorPadding))\n" + s[j:]
impor = ["androidx.compose.animation.core.Animatable", "androidx.compose.animation.core.tween", "androidx.compose.foundation.Canvas",
    "androidx.compose.foundation.layout.size", "androidx.compose.runtime.*", "androidx.compose.ui.geometry.Offset",
    "androidx.compose.ui.geometry.Size", "androidx.compose.ui.graphics.Brush", "androidx.compose.ui.graphics.Color",
    "androidx.compose.ui.graphics.Path", "androidx.compose.ui.graphics.StrokeCap", "androidx.compose.ui.graphics.drawscope.Stroke",
    "androidx.compose.ui.graphics.drawscope.rotate", "androidx.compose.ui.graphics.drawscope.scale",
    "androidx.compose.ui.graphics.drawscope.translate", "kotlin.math.cos", "kotlin.math.sin"]
have = set(s.splitlines())
s = s.replace("import ", "".join(f"import {x}\n" for x in impor if f"import {x}" not in have) + "import ", 1) + arwah
p.write_text(s)
