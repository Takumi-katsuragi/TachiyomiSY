set -e
python3 komik/pasang.py
sed -i 's|rootProject.file("komik/debug.keystore")|file("../komik/debug.keystore")|' app/build.gradle.kts
python3 komik/badge.py
sed -i 's|viewModelScope.launchNonCancellable {|viewModelScope.launch(Dispatchers.IO) {|' app/src/main/java/eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt
python3 komik/profil.py
python3 komik/tensei.py
python3 komik/baru.py
python3 komik/wrapped.py
python3 komik/tampilan.py
python3 komik/menu.py
python3 komik/satu.py
python3 komik/mata.py
python3 komik/tahunbaru.py
python3 komik/rahasia.py
python3 komik/bocor.py
python3 komik/kunci.py
