# One Braincell

[English](../README.md)

![One Braincell](one-braincell.jpg)

**Bütün yapay zekâların tek bir beyin hücresini paylaşır.** Tek klasörde ikinci bir beyin: Claude Code, Codex, Antigravity ve öteki yapay zekâ araçların aynı tercihleri, aynı kararları ve projelerinin aynı son durumunu kullanır. Birine söylediğini ötekiler de bir sonraki sohbetlerinde kullanabilir.

Hepsi kendi bilgisayarında duran düz metindir. İstediğin dosyayı açar, değiştirir ya da silersin. Kurulacak program ve açılacak hesap yoktur. Sana gereken tek şey `brain` klasörü.

Klasördeki metinler İngilizcedir, çünkü onları yapay zekâ okur. Araçlarla Türkçe konuşursun, onlar da sana Türkçe cevap verir.

## Nerede çalışır?

Bilgisayarındaki dosyaları açabilen ve kendi talimatlarını yazabildiğin her yapay zekâ aracında: Claude Code (Claude masaüstü uygulamasının **Code** sekmesi ya da terminal), Codex, Antigravity, Copilot, Cursor (yeni adı Grok Build), OpenCode ve [yirmi kadar araç daha](../brain/SETUP.md#tools). Claude, ChatGPT ya da Gemini uygulamasındaki normal sohbet bu klasörü okuyamaz.

## Neler söyleyebilirsin?

Aracı her zamanki gibi düzelt, tekrar gerekecek düzeltmeleri kendisi kaydeder. Bunları da söyleyebilirsin:

- «Hakkımda ne biliyorsun? Nerede yazıyor?» Kayıtlı olanları listeler ve dosyaların adını verir.
- «O kuralın eski hâlini geri getir.» Değişen her kural geçmişte saklanır, yani değişikliği geri alabilirsin.
- «Bunu tamamen sil.» Satırı ve geçmişteki kopyalarını siler.
- «Bana özeti ver.» Son özetten beri ne kaydedildiğini gösterir, yanlış olanı geri alırsın. Her hafta kendisi önerir. «Özet ayda bir olsun» ya da «özet hiç olmasın» diyebilirsin.
- «Beni ne bekliyor?» Bütün projelerinde sırada ne olduğunu listeler.
- «Beynimi denetle.» Çelişen, eskimiş, belirsiz ve tehlikeli satırları bulur, sen onaylamadan hiçbirini değiştirmez.
- «Sormadan neleri yapabilirsin?» Sınırlarını tek mesajda belirlersin. Silme, gönderme, harcama ve yayınlama «önce sor» olarak kalır.
- «Bu afişi beğendim.» Neyi beğendiğini kaydeder. Bunlar zamanla varsayılan stilin olur, bir proje için başka bir stil söyleyebilirsin.
- «İşini denetle.» Biten işi istediklerinle tek tek karşılaştırır. Bunu yalnız sen isteyince ya da adını verdiğin iş türlerinde yapar.
- «Bunu sıkı denetle.» İşi yapmamış bir yardımcı, işin yanlış olduğunu kanıtlamaya çalışır.
- «C:/Users/you/Notes klasöründeki notlarımı ortak beynime bağla.» Obsidian kasan gibi, zaten var olan notlar içindir. Notlar yerinde kalır, araçların iş gerektirdiğinde doğru notu açar.
- «Ortak beynimi güncelle.» Yenilikleri gösterir ve önce sorar. Kendi dosyaların değişmez.
- «Ortak beynimin bağlantısını kes.» Eklediği satırları geri alır. Bunu her araçta ayrı söyle.

Aynı soruya üç ayrı sohbette aynı cevabı verirsen araç bunu kural yapar ve bir daha sormaz. Küçük modeller saymayı çoğu zaman unutur.

Araçların hangi metne uyduğunu önceden okuyabilirsin (İngilizce): [Kaydetme](../brain/SAVE.md), [Bakım](../brain/CARE.md), [Kurulum](../brain/SETUP.md).

## Başla

Bu araçlardan birinde, herhangi bir proje klasöründe yeni bir sohbet aç. [İngilizce sayfadaki kurulum metnini](../README.md#start) kopyalayıp yapıştır ve altına şunu ekle:

```text
Speak Turkish with me.
```

1. Araç klasörü kopyalar ve klasörü her sohbette okuyup içine kaydedebilmek için kendi ayarına ekleyeceği satırları gösterir. Sen onaylamadan ayarına dokunmaz.
2. Hakkında zaten bildiği en çok beş şeyi, nereden bildiğiyle birlikte önerebilir. Neyin kaydedileceğini sen seçersin.
3. Sıradaki aracın için tek bir cümle verir. O cümleyi öteki araca söylersin, ikisi de aynı klasörü kullanır.

Sonra yeni bir sohbet aç. Önceden açık olan sohbetler klasörü henüz bilmez.

## Güvenmeden önce

- Klasördeki dosyalar kısadır. Araçların onlara uyacağı için önce kendin oku.
- Aracın okuduğu her şey, sohbetlerin gibi, o aracın şirketine gider. Şifre yazma, bütün araçlarına söylemeyeceğin bir şeyi de yazma.
- Bağlı her araç klasörün tamamını okuyabilir ve değiştirebilir.
- Araç, internette okuduğu bir şeyi senin isteğin sanıp kaydedebilir. Her kaydı sana söylemesi istenir, o satırı oku. Tuhaf davranırsa hangi kurala uyduğunu sor.
- Araçlar metne iyi uyar ama onları zorlayan bir şey yoktur.

Windows'ta Claude Code ve Codex ile, kısmen de Antigravity ile denendi (21 adımın 20'si doğru). En yeni özellikler çoğunlukla Claude Code ile, bir kez de Codex ile denendi. Öteki araçların kurulum satırları kendi belgelerinden geliyor. O araçları, macOS'u ve Linux'u henüz denemedik. Bütün sonuçlar: [Evidence](evidence.md) (İngilizce). Benzer projelerle farkı: [Comparison](comparison.md) (İngilizce).
