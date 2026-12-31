import pathlib

p = pathlib.Path("app/src/main/java/eu/kanade/tachiyomi/ui/home/HomeScreen.kt")
s = p.read_text()

def ubah(cari, ganti):
    global s
    assert cari in s, f"Titik pasang hilang: {cari[:50]}"
    s = s.replace(cari, ganti, 1)

ubah("        if (tabletUi) navigationSuiteState.show()\n",
     "        if (tabletUi) navigationSuiteState.show() else navigationSuiteState.hide()\n")
ubah("""        if (tabletUi || it.visible) {
            navigationSuiteState.show()
        } else {
            navigationSuiteState.hide()
        }
""", """        tampilMenu = it.visible
        if (tabletUi) navigationSuiteState.show()
""")
ubah("    ResultEffect<ShowBottomNavEvent> {", "    var tampilMenu by remember { mutableStateOf(true) }\n    ResultEffect<ShowBottomNavEvent> {")
ubah("            TABS\n", "            if (tabletUi) TABS\n")
ubah("""    ) {
        val tabStateHolder = rememberSaveableStateHolder()
""", """    ) {
        androidx.compose.foundation.layout.Column(Modifier.background(Color(0xFF2A0C18))) {
        androidx.compose.foundation.layout.Box(
            Modifier.weight(1f).then(
                if (!tabletUi && tampilMenu) Modifier.consumeWindowInsets(WindowInsets.navigationBars) else Modifier,
            ),
        ) {
        val tabStateHolder = rememberSaveableStateHolder()
""")
ubah("""        )
    }

    // SY -->
    // Saved""", """        )
        }
        if (!tabletUi && tampilMenu) {
            MenuMelayang(
                TABS.filter { (it != TopLevelRoute.Updates || showNavUpdates) && (it != TopLevelRoute.History || showNavHistory) },
                tabNavigator,
                alwaysShowLabel,
            )
        }
        }
    }

    // SY -->
    // Saved""")

s += '''
@Composable
private fun MenuMelayang(tabs: List<TopLevelRoute>, tabNavigator: Navigator, semuaLabel: Boolean) {
    val resultEventBus = LocalResultEventBus.current
    val bentuk = RoundedCornerShape(32.dp)
    androidx.compose.foundation.layout.Row(
        Modifier.navigationBarsPadding().padding(horizontal = 12.dp, vertical = 8.dp).fillMaxWidth()
            .shadow(12.dp, bentuk)
            .background(Color(0xFF1D1428), bentuk)
            .border(1.5.dp, Color(0xFFE0B64F), bentuk)
            .padding(6.dp),
        verticalAlignment = androidx.compose.ui.Alignment.CenterVertically,
    ) {
        for (tab in tabs) {
            val dipilih = tabNavigator.current == tab
            val isi = tab.options(dipilih)
            val warna = if (dipilih) Color(0xFFE0B64F) else Color(0xFFF3E6C4)
            val lencana = tabBadge(tab)
            androidx.compose.foundation.layout.Column(
                Modifier.weight(1f)
                    .clip(RoundedCornerShape(24.dp))
                    .background(if (dipilih) Color(0xFF4A2038) else Color.Transparent)
                    .clickable {
                        if (!dipilih) {
                            tabNavigator.replaceAll(tab)
                        } else {
                            resultEventBus.sendResult(resultKey = tab.reselectEventKey, result = Unit)
                        }
                    }
                    .padding(vertical = 8.dp),
                horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
            ) {
                androidx.compose.material3.BadgedBox(badge = { lencana?.invoke() }) {
                    Icon(painter = isi.icon, contentDescription = isi.title, tint = warna)
                }
                if (semuaLabel || dipilih) {
                    Text(isi.title, color = warna, style = MaterialTheme.typography.labelSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
        }
    }
}
'''
impor = ["androidx.compose.foundation.background", "androidx.compose.foundation.border", "androidx.compose.foundation.clickable",
    "androidx.compose.foundation.layout.WindowInsets", "androidx.compose.foundation.layout.consumeWindowInsets",
    "androidx.compose.foundation.layout.fillMaxWidth", "androidx.compose.foundation.layout.navigationBars",
    "androidx.compose.foundation.layout.navigationBarsPadding", "androidx.compose.foundation.layout.padding",
    "androidx.compose.foundation.shape.RoundedCornerShape", "androidx.compose.ui.draw.clip", "androidx.compose.ui.draw.shadow",
    "androidx.compose.ui.graphics.Color", "androidx.compose.ui.unit.dp", "androidx.compose.runtime.getValue",
    "androidx.compose.runtime.setValue", "androidx.compose.runtime.mutableStateOf", "androidx.compose.ui.Modifier"]
baris = set(s.splitlines())
s = s.replace("import ", "".join(f"import {x}\n" for x in impor if f"import {x}" not in baris) + "import ", 1)
p.write_text(s)
