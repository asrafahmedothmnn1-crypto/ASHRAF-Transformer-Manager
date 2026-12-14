package com.ashraf.photoprotect

import android.content.ContentValues
import android.net.Uri
import android.os.Bundle
import android.provider.MediaStore
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.exifinterface.media.ExifInterface
import java.io.File
import java.security.MessageDigest
import java.util.Locale
import java.util.UUID
import org.json.JSONObject

class MainActivity : ComponentActivity() {
    private lateinit var status: TextView
    private val picker = registerForActivityResult(ActivityResultContracts.PickMultipleVisualMedia(50)) { uris ->
        if (uris.isNullOrEmpty()) status.text = "لم يتم اختيار صور." else processImages(uris)
    }

    private fun privateId(): String {
        val prefs = getSharedPreferences("private_identity", MODE_PRIVATE)
        var id = prefs.getString("id", null)
        if (id == null) {
            id = "ASH-SH-" + UUID.randomUUID().toString().replace("-", "").take(12).uppercase(Locale.US)
            prefs.edit().putString("id", id).apply()
        }
        return id
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(28, 36, 28, 28)
            gravity = Gravity.TOP
        }
        root.addView(TextView(this).apply {
            text = "ASHRAF PHOTO PROTECT"
            textSize = 22f
            setTypeface(null, android.graphics.Typeface.BOLD)
        })
        root.addView(TextView(this).apply {
            text = "نظام توثيق الصور محلياً — دون حساب أو نسخ سحابي"
            textSize = 14f
            setPadding(0, 12, 0, 24)
        })
        root.addView(Button(this).apply {
            text = "استيراد صور من الهاتف"
            setOnClickListener {
                picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
            }
        }, ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        root.addView(TextView(this).apply {
            text = "يُنشأ معرّف خاص ثابت مرة واحدة على هذا الهاتف، ويُستخدم في جميع سجلاتك."
            textSize = 13f
            setPadding(0, 16, 0, 12)
        })
        status = TextView(this).apply {
            text = "اختر الصور لبدء توثيقها."
            textSize = 14f
            setPadding(0, 12, 0, 12)
        }
        root.addView(status)
        val scroll = ScrollView(this)
        scroll.addView(root)
        setContentView(scroll)
    }

    private fun sha256(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    private fun processImages(uris: List<Uri>) {
        status.text = "جارٍ توثيق الصور..."
        Thread {
            val base = File(filesDir, "photo_archive").apply { mkdirs() }
            val originals = File(base, "originals").apply { mkdirs() }
            val proofs = File(base, "proof_records").apply { mkdirs() }
            val prefs = getSharedPreferences("sequence", MODE_PRIVATE)
            var seq = prefs.getInt("next", 1)
            var done = 0
            val errors = mutableListOf<String>()

            for (uri in uris) {
                try {
                    val bytes = contentResolver.openInputStream(uri)?.use { it.readBytes() }
                        ?: throw IllegalStateException("تعذر قراءة الصورة")
                    val hash = sha256(bytes)
                    val mime = contentResolver.getType(uri) ?: "application/octet-stream"
                    val ext = when (mime.lowercase(Locale.US)) {
                        "image/jpeg", "image/jpg" -> ".jpg"
                        "image/png" -> ".png"
                        "image/webp" -> ".webp"
                        "image/heic", "image/heif" -> ".heic"
                        else -> ".img"
                    }
                    val serial = "ASH-" + "%06d".format(seq)
                    val originalFile = File(originals, serial + ext)
                    originalFile.writeBytes(bytes)

                    val proof = JSONObject().apply {
                        put("private_id", privateId())
                        put("serial", serial)
                        put("sha256_original", hash)
                        put("mime_type", mime)
                        put("recorded_at_device", System.currentTimeMillis())
                        put("original_file", originalFile.name)
                        put("note", "وقت الجهاز ليس ختمًا زمنيًا مستقلاً؛ الهاش يثبت تطابق الملف فقط.")
                    }
                    File(proofs, "$serial.json").writeText(proof.toString(2), Charsets.UTF_8)

                    val values = ContentValues().apply {
                        put(MediaStore.Images.Media.DISPLAY_NAME, serial + ext)
                        put(MediaStore.Images.Media.MIME_TYPE, mime)
                        put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/AshrafPhotoProtect")
                        put(MediaStore.Images.Media.IS_PENDING, 1)
                    }
                    val outUri = contentResolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                        ?: throw IllegalStateException("تعذر إنشاء نسخة المشاركة")
                    contentResolver.openOutputStream(outUri)?.use { it.write(bytes) }
                    if (ext == ".jpg") {
                        try {
                            contentResolver.openFileDescriptor(outUri, "rw")?.use { pfd ->
                                val exif = ExifInterface(pfd.fileDescriptor)
                                exif.setAttribute(ExifInterface.TAG_USER_COMMENT,
                                    "PrivateDoc=" + privateId() + ";Serial=" + serial + ";SHA256=" + hash)
                                exif.saveAttributes()
                            }
                        } catch (_: Exception) { }
                    }
                    val ready = ContentValues().apply { put(MediaStore.Images.Media.IS_PENDING, 0) }
                    contentResolver.update(outUri, ready, null, null)
                    seq++
                    done++
                } catch (e: Exception) {
                    errors.add(e.message ?: "خطأ غير معروف")
                }
            }
            prefs.edit().putInt("next", seq).apply()
            runOnUiThread {
                status.text = "اكتمل توثيق $done من " + uris.size + " صورة.\nالأصول وسجلات الإثبات محفوظة داخل مساحة التطبيق الخاصة.\nنسخ المشاركة في: Pictures/AshrafPhotoProtect" +
                    if (errors.isNotEmpty()) "\nأخطاء: " + errors.joinToString("؛ ") else ""
            }
        }.start()
    }
}
