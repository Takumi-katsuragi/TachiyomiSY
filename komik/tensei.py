import pathlib, shutil

def ubah(file, cari, ganti):
    p = pathlib.Path(file)
    s = p.read_text()
    assert cari in s, f"Titik pasang hilang: {file}"
    p.write_text(s.replace(cari, ganti, 1))

badge = ("390f", "4090", "71e6", "7ce3", "93f7", "9b41", "d9af", "f061")
ikon = [f for f in pathlib.Path("komik").iterdir()
        if f.suffix.lower() in (".png", ".jpg", ".jpeg") and not f.name.startswith(badge)]
assert len(ikon) == 1, f"Harus ada tepat 1 gambar ikon di folder komik, ketemu: {[f.name for f in ikon]}"
folder = pathlib.Path("app/src/main/res/drawable-nodpi")
(folder / "komik_ikon.png").unlink(missing_ok=True)
shutil.copy(ikon[0], folder / ("komik_ikon" + ikon[0].suffix.lower()))
shutil.copy(ikon[0], "app/src/main/assets/komik/ikon.png")

ubah("i18n/src/commonMain/moko-resources/base/strings.xml", ">KomikQuest</string>", ">Dokuten</string>")
ubah("app/src/main/res/values/themes.xml", "@drawable/ic_tachi_splash", "@drawable/komik_ikon")

kt = '''package komik

import android.graphics.BitmapFactory
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import kotlinx.coroutines.delay

@Composable
fun Pembuka() {
    var tampil by rememberSaveable { mutableStateOf(true) }
    if (!tampil) return
    LaunchedEffect(Unit) {
        delay(2000)
        tampil = false
    }
    val c = LocalContext.current
    val ikon = remember {
        c.assets.open("komik/ikon.png").use {
            BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = 2 })!!.asImageBitmap()
        }
    }
    Dialog(onDismissRequest = { tampil = false }, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(Modifier.fillMaxSize(), color = Color.Black) {
            Column(verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                Image(ikon, null, Modifier.size(260.dp))
                Spacer(Modifier.height(20.dp))
                Text(
                    "Dokusha no Tensei",
                    color = Color(0xFFE0B64F),
                    fontSize = 28.sp,
                    fontFamily = FontFamily.Serif,
                    fontWeight = FontWeight.Bold,
                )
            }
        }
    }
}
'''
pathlib.Path("app/src/main/java/komik/Pembuka.kt").write_text(kt)

ubah("app/src/main/java/eu/kanade/tachiyomi/ui/main/MainActivity.kt",
     "        setComposeContent {\n",
     "        setComposeContent {\n            komik.Pembuka()\n")
