import pathlib

J = "app/src/main/java/"
S = J + "eu/kanade/presentation/more/settings/screen/"

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    p.write_text(s.replace(cari, ganti, 1))

def buang(file, awal):
    p = pathlib.Path(file)
    s = p.read_text()
    i = s.index(awal)
    j, dalam = s.index("(", i), 0
    while True:
        dalam += {"(": 1, ")": -1}.get(s[j], 0)
        if dalam == 0:
            break
        j += 1
    j += 2 if s[j + 1] == "," else 1
    p.write_text(s[:i].rstrip(" ") + s[j:].lstrip("\n"))

# pengaturan
ubah(S + "SettingsMainScreen.kt", """        Item(
            titleRes = SYMR.strings.pref_category_eh,
            subtitleRes = SYMR.strings.pref_ehentai_summary,
            icon = SYBrands.EHentai,
            screen = SettingsEhScreen,
        ),
""", "")
ubah(S + "SettingsSearchScreen.kt", "    SettingsEhScreen,\n", "")
p = pathlib.Path(S + "SettingsBrowseScreen.kt")
s = p.read_text()
k = s.rindex("Preference.PreferenceItem.MultiSelectListPreference(", 0, s.index("preference = sourcePreferences.enabledContentWarnings"))
p.write_text(s[:k] + "HAPUS" + s[k:])
buang(str(p), "HAPUSPreference")
p = pathlib.Path(S + "SettingsAdvancedScreen.kt")
s = p.read_text()
k = s.rindex("Preference.PreferenceItem.SwitchPreference(", 0, s.index("preference = exhPreferences.isHentaiEnabled"))
p.write_text(s[:k] + "HAPUS" + s[k:])
buang(str(p), "HAPUSPreference")

# menu titik tiga
p = pathlib.Path(J + "eu/kanade/presentation/more/MoreScreen.kt")
p.write_text("".join(b for b in p.read_text().splitlines(True) if "eh_batch_add" not in b))

# link dari browser
ubah(J + "exh/ui/intercept/InterceptActivity.kt", "        super.onCreate(savedInstanceState)\n",
     """        super.onCreate(savedInstanceState)
        if (!komik.Rahasia.keadaan.value.first) {
            finish()
            return
        }
""")

# jadwal, pembaruan latar, widget
ubah(J + "mihon/feature/upcoming/UpcomingViewModel.kt", ".map { it.toUpcomingUIModels() }",
     ".map { l -> l.filter { komik.Rahasia.boleh(it.source) }.toUpcomingUIModels() }")
ubah(J + "eu/kanade/tachiyomi/data/library/LibraryUpdateWorker.kt",
     "        val libraryManga = getLibraryManga.await()\n",
     "        val libraryManga = getLibraryManga.await()\n            .filterNot { komik.Rahasia.terlarang(applicationContext, it.manga.source) }\n")
ubah("presentation-widget/src/main/java/tachiyomi/presentation/widget/BaseUpdatesGridGlanceWidget.kt",
     "rawData.prepareData(context, rowCount, columnCount)",
     """val id18 = context.getSharedPreferences("komik", Context.MODE_PRIVATE)
                            .getStringSet("id18", emptySet()).orEmpty() + setOf("6901", "6902")
                        rawData.filterNot { it.sourceId.toString() in id18 }.prepareData(context, rowCount, columnCount)""")

# kunci dan kembali ke awal
R = J + "komik/Rahasia.kt"
ubah(R, "    private var terpasang = false\n", """    private var terpasang = false
    private var bersih = false

    fun terlarang(c: Context, id: Long): Boolean {
        if (keadaan.value.first) return false
        val simpanan = c.getSharedPreferences("komik", Context.MODE_PRIVATE).getStringSet("id18", emptySet()).orEmpty()
        return id in bawaan || id.toString() in simpanan
    }
""")
ubah(R, "                override fun onStop(owner: LifecycleOwner) = atur(false)\n",
     """                override fun onStop(owner: LifecycleOwner) {
                    if (keadaan.value.first) {
                        bersih = true
                        atur(false)
                    }
                }

                override fun onStart(owner: LifecycleOwner) {
                    if (!bersih) return
                    bersih = false
                    val buka = c.packageManager.getLaunchIntentForPackage(c.packageName) ?: return
                    buka.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK or android.content.Intent.FLAG_ACTIVITY_CLEAR_TASK)
                    c.startActivity(buka)
                }
""")

# hapus catatan statistik sumber 18+
ubah(R, '            .putStringSet("id18", keadaan.value.second.map { it.toString() }.toSet()).apply()\n',
     '''            .putStringSet("id18", keadaan.value.second.map { it.toString() }.toSet()).apply()
        val nama = daftar.filter { it.contentWarning == ContentWarning.NSFW }
            .flatMap { e -> e.sources.map { it.name } } + listOf("E-Hentai", "ExHentai")
        val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
        val hapus = d.edit()
        d.all.keys.filter { k -> k.startsWith("s_") && k.substringAfter("|") in nama }.forEach { hapus.remove(it) }
        hapus.apply()
''')
