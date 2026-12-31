import pathlib, re

P = "presentation-core/src/main/java/tachiyomi/presentation/core/"
A = "app/src/main/java/eu/kanade/presentation/"
EMAS = "androidx.compose.ui.graphics.Color(0xFFE0B64F)"
KARTU = "androidx.compose.ui.graphics.Color(0xFF1D1428)"
BULAT = "androidx.compose.foundation.shape.RoundedCornerShape(12.dp)"

def ubah(file, cari, ganti, impor=()):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    s = s.replace(cari, ganti, 1)
    baris = set(s.splitlines())
    tambah = "".join(f"import {x}\n" for x in impor if f"import {x}" not in baris)
    p.write_text(s.replace("import ", tambah + "import ", 1))

BG = "androidx.compose.foundation.background"
BD = "androidx.compose.foundation.border"
PD = "androidx.compose.foundation.layout.padding"
DP = "androidx.compose.ui.unit.dp"
kartu = f".padding(horizontal = 12.dp, vertical = 4.dp).background({KARTU}, {BULAT}).border(1.dp, {EMAS}, {BULAT})"

ubah(P + "components/material/Scaffold.kt", "modifier = modifier.nestedScroll(topBarScrollBehavior.nestedScrollConnection),",
     """modifier = modifier.nestedScroll(topBarScrollBehavior.nestedScrollConnection).background(
            androidx.compose.ui.graphics.Brush.verticalGradient(
                listOf(androidx.compose.ui.graphics.Color(0xFF120C18), androidx.compose.ui.graphics.Color(0xFF24103A), androidx.compose.ui.graphics.Color(0xFF2A0C18)),
            ),
        ),""", [BG])
ubah(P + "components/material/Scaffold.kt", "containerColor = containerColor,",
     "containerColor = if (containerColor == MaterialTheme.colorScheme.background) Color.Transparent else containerColor,")

ubah(A + "manga/components/MangaCover.kt", ".clip(shape)\n", f".clip(shape)\n                .border(1.5.dp, {EMAS}, shape)\n", [BD, DP])
ubah(A + "browse/components/BaseSourceItem.kt", "modifier = modifier,", f"modifier = modifier{kartu},", [BG, BD, PD, DP])
ubah(A + "history/components/HistoryItem.kt", "modifier = modifier\n            .clickable", f"modifier = modifier\n            {kartu}\n            .clickable", [BG, BD, PD, DP])

ubah(A + "components/AppBar.kt", "                text = it,\n                maxLines = 1,",
     f"""                text = "✦ $it",
                color = {EMAS},
                fontFamily = androidx.compose.ui.text.font.FontFamily.Serif,
                maxLines = 1,""")
ubah(A + "history/HistoryScreen.kt", "AppBarTitle(stringResource(MR.strings.history))", 'AppBarTitle("Log Petualangan")')

t = pathlib.Path(A + "components/TabbedScreen.kt")
s, n = re.subn(r"stringResource\(titleRes\)", 'if (titleRes == tachiyomi.i18n.MR.strings.browse) "Gerbang Dunia" else stringResource(titleRes)', t.read_text(), count=1)
assert n == 1, "judul Jelajahi"
t.write_text(s)

ubah(P + "components/material/PullRefresh.kt", "private fun Arwah(", "internal fun Arwah(")
f = pathlib.Path(P + "screens/EmptyScreen.kt")
s, n = re.subn(r"CompositionLocalProvider\(LocalLayoutDirection provides LayoutDirection\.Ltr\) \{[\s\S]*?\n        \}\n",
               "tachiyomi.presentation.core.components.material.Arwah({ 0.1f }, false, Modifier)\n", f.read_text(), count=1)
assert n == 1, "layar kosong"
f.write_text(s)
