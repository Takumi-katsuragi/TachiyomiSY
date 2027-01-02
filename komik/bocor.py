import pathlib

J = "app/src/main/java/eu/kanade/"

def ubah(file, cari, ganti, semua=False):
    p = pathlib.Path(J + file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    p.write_text(s.replace(cari, ganti) if semua else s.replace(cari, ganti, 1))

# halaman pengaturan sumber
ubah("domain/source/interactor/GetLanguagesWithSources.kt",
     "it.id in BlacklistedSources.HIDDEN_SOURCES }",
     "it.id in BlacklistedSources.HIDDEN_SOURCES || !komik.Rahasia.boleh(it.id) }")

# migrasi
ubah("domain/source/interactor/GetSourcesWithFavoriteCount.kt",
     ".filterNot { it.first.isLocal() }",
     ".filterNot { it.first.isLocal() || !komik.Rahasia.boleh(it.first.id) }")

# pencarian global dan feed
ubah("tachiyomi/source/AndroidSourceManager.kt",
     "it.id !in BlacklistedSources.HIDDEN_SOURCES\n",
     "it.id !in BlacklistedSources.HIDDEN_SOURCES && komik.Rahasia.boleh(it.id)\n", semua=True)
