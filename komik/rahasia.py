import hashlib, os, pathlib, re

sandi = os.environ.get("KATA_SANDI", "")
assert len(sandi) >= 6, "Secret KATA_SANDI belum ada atau kurang dari 6 karakter"
J = "app/src/main/java/"

def ubah(file, cari, ganti, impor=()):
    p = pathlib.Path(J + file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file} -> {cari[:50]}"
    s = s.replace(cari, ganti, 1)
    baris = set(s.splitlines())
    p.write_text(s.replace("import ", "".join(f"import {x}\n" for x in impor if f"import {x}" not in baris) + "import ", 1))

kt = '''package komik

import android.content.Context
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.lifecycle.DefaultLifecycleObserver
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.ProcessLifecycleOwner
import eu.kanade.tachiyomi.extension.model.Extension
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.update
import mihon.app.di.appGraph
import mihon.domain.extension.model.ContentWarning
import java.security.MessageDigest

object Rahasia {
    private val bawaan = setOf(6901L, 6902L)

    // buka or not, and the ids of 18+ sources
    val keadaan = MutableStateFlow(false to bawaan)
    private var terpasang = false

    fun rahasia(id: Long) = id in keadaan.value.second
    fun boleh(id: Long) = rahasia(id) == keadaan.value.first
    fun cocok(w: ContentWarning) = (w == ContentWarning.NSFW) == keadaan.value.first
    fun atur(buka: Boolean) = keadaan.update { buka to it.second }

    fun muat(c: Context) {
        val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
        val lama = d.getStringSet("id18", emptySet()).orEmpty().map { it.toLong() }
        keadaan.update { it.first to (bawaan + lama) }
        if (terpasang) return
        terpasang = true
        ProcessLifecycleOwner.get().lifecycle.addObserver(
            object : DefaultLifecycleObserver {
                override fun onStop(owner: LifecycleOwner) = atur(false)
            },
        )
    }

    fun catat(c: Context, daftar: List<Extension.Loaded>) {
        val ids = daftar.filter { it.contentWarning == ContentWarning.NSFW }.flatMap { e -> e.sources.map { it.id } }
        keadaan.update { it.first to (it.second + ids) }
        c.getSharedPreferences("komik", Context.MODE_PRIVATE).edit()
            .putStringSet("id18", keadaan.value.second.map { it.toString() }.toSet()).apply()
    }

    fun benar(s: String) = MessageDigest.getInstance("SHA-256").digest(("dokuten:" + s).toByteArray())
        .joinToString("") { "%02x".format(it) } == "__HASH__"
}

@Composable
fun Jaga() {
    val c = LocalContext.current.applicationContext
    remember { Rahasia.muat(c) }
    LaunchedEffect(Unit) {
        val d = c.getSharedPreferences("komik", Context.MODE_PRIVATE)
        if (!d.getBoolean("repo_ok", false)) {
            val hasil = listOf(
                "https://github.com/suwayomi/tachiyomi-extension/raw/repo/index.pb",
                "https://cdn.jsdelivr.net/gh/keiyoushi/extensions@repo/index.pb",
            ).map { c.appGraph.extensionStoreRepository.insert(it) }
            if (hasil.all { it.isSuccess }) d.edit().putBoolean("repo_ok", true).apply()
        }
    }
    LaunchedEffect(Unit) {
        c.appGraph.extensionManager.loadedExtensionsFlow.collect { Rahasia.catat(c, it) }
    }
}

@Composable
fun KetukTiga(aktif: Boolean, isi: @Composable () -> Unit) {
    var jumlah by remember { mutableIntStateOf(0) }
    var terakhir by remember { mutableLongStateOf(0L) }
    var tanya by remember { mutableStateOf(false) }
    var ketik by remember { mutableStateOf("") }
    Box(
        Modifier.clickable(interactionSource = remember { MutableInteractionSource() }, indication = null, enabled = aktif) {
            val kini = System.currentTimeMillis()
            jumlah = if (kini - terakhir < 600) jumlah + 1 else 1
            terakhir = kini
            if (jumlah == 3) {
                jumlah = 0
                if (Rahasia.keadaan.value.first) Rahasia.atur(false) else tanya = true
            }
        },
    ) { isi() }
    if (tanya) {
        AlertDialog(
            onDismissRequest = { tanya = false; ketik = "" },
            text = { OutlinedTextField(ketik, { ketik = it }, singleLine = true, visualTransformation = PasswordVisualTransformation()) },
            confirmButton = {
                TextButton({
                    if (Rahasia.benar(ketik)) Rahasia.atur(true)
                    tanya = false
                    ketik = ""
                }) { Text("OK") }
            },
        )
    }
}
'''
kt = kt.replace("__HASH__", hashlib.sha256(("dokuten:" + sandi).encode()).hexdigest())
pathlib.Path(J + "komik/Rahasia.kt").write_text(kt)

ubah("eu/kanade/tachiyomi/ui/main/MainActivity.kt", "            komik.Pembuka()\n", "            komik.Jaga()\n            komik.Pembuka()\n")

t = pathlib.Path(J + "eu/kanade/presentation/components/TabbedScreen.kt")
s, n = re.subn(r"titleContent = \{ (AppBarTitle\(.*\)) \},", r"titleContent = { komik.KetukTiga(titleRes == tachiyomi.i18n.MR.strings.browse) { \1 } },", t.read_text(), count=1)
assert n == 1, "judul"
t.write_text(s)

C = "kotlinx.coroutines.flow.combine"
ubah("eu/kanade/domain/source/interactor/GetEnabledSources.kt", "            .distinctUntilChanged()\n",
     "            .combine(komik.Rahasia.keadaan) { l, _ -> l.filter { komik.Rahasia.boleh(it.id) } }\n            .distinctUntilChanged()\n", [C])

f = "eu/kanade/domain/extension/interactor/GetExtensionsByType.kt"
p = pathlib.Path(J + f)
s = p.read_text().rstrip()
assert s.endswith("        }\n    }\n}"), "ekstensi"
s = s[:-len("    }\n}")].rstrip() + '''.combine(komik.Rahasia.keadaan) { e, _ ->
            e.copy(
                updates = e.updates.filter { komik.Rahasia.cocok(it.contentWarning) },
                loaded = e.loaded.filter { komik.Rahasia.cocok(it.contentWarning) },
                available = e.available.filter { komik.Rahasia.cocok(it.contentWarning) },
                notLoaded = e.notLoaded.filter { komik.Rahasia.cocok(it.contentWarning) },
            )
        }
    }
}
'''
p.write_text(s)
ubah(f, "import ", f"import {C}\nimport ") if f"import {C}\n" not in p.read_text() else None

ubah("eu/kanade/tachiyomi/ui/history/HistoryViewModel.kt", 'getHistory.subscribe(query ?: "")',
     'getHistory.subscribe(query ?: "").combine(komik.Rahasia.keadaan) { l, _ -> l.filter { komik.Rahasia.boleh(it.coverData.sourceId) } }', [C])
ubah("eu/kanade/tachiyomi/ui/library/LibraryViewModel.kt", "getLibraryManga.subscribe(),",
     "getLibraryManga.subscribe().combine(komik.Rahasia.keadaan) { l, _ -> l.filter { komik.Rahasia.boleh(it.manga.source) } },", [C])

u = "eu/kanade/tachiyomi/ui/updates/UpdatesViewModel.kt"
p = pathlib.Path(J + u)
s = p.read_text()
i = s.index("getUpdates.subscribe(")
j, dalam = s.index("(", i), 0
while True:
    dalam += {"(": 1, ")": -1}.get(s[j], 0)
    if dalam == 0:
        break
    j += 1
p.write_text(s[:j + 1] + ".combine(komik.Rahasia.keadaan) { l, _ -> l.filter { komik.Rahasia.boleh(it.sourceId) } }" + s[j + 1:])
ubah(u, "import ", f"import {C}\nimport ") if f"import {C}\n" not in p.read_text() else None

ubah("eu/kanade/tachiyomi/ui/reader/ReaderViewModel.kt", "manga?.let { sourceManager.getOrStub(it.source).name }, manga?.genre.orEmpty()",
     "manga?.takeUnless { komik.Rahasia.rahasia(it.source) }?.let { sourceManager.getOrStub(it.source).name }, manga?.takeUnless { komik.Rahasia.rahasia(it.source) }?.genre.orEmpty()")
