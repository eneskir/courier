# One Braincell

[English](../README.md)

![Kel, çok kaslı, gri bir adam. Sağ kulağında Claude (Opus 5.6), sol kulağında Codex (Astra 6.3), alnında one braincell (tek beyin hücresi) yazıyor. Arkada öteki yapay zekâ araçlarının adları soluk görünüyor.](one-braincell.jpg)

**Kullandığın bütün yapay zekâlar tek bir beyin hücresini paylaşıyor.** Tek klasörde ikinci bir beyin: Claude Code, Codex, Antigravity ve kullandığın öteki yapay zekâ araçları senin tercihlerini, kararlarını ve projelerinin son durumunu aynı yerden okur. Birinin bu klasöre kaydettiğini ötekiler de bir sonraki sohbetlerinde kullanabilir.

Klasördeki her şey senin bilgisayarında duran düz metindir. Bir aracın okuduğu kısım, sohbetlerin gibi, o aracı yapan şirkete gider. İstediğin dosyayı açar, değiştirir ya da silersin. Zaten kullandığın yapay zekâ araçlarından başka program kurman ya da hesap açman gerekmez. Bu projeden sana gereken tek şey `brain` klasörü. Aşağıda “ortak beyin” dediğimiz bu klasördür: Araçların onu ortak kullanır, başka insanlarla paylaşılmaz.

Klasördeki metinler İngilizcedir, çünkü onları yapay zekâ okur. Araçlarla Türkçe konuşursun, onlar da sana Türkçe cevap verir.

## Nerede çalışır?

Bilgisayarındaki dosyaları açabilen ve kendi talimatlarını yazabildiğin yapay zekâ araçları için hazırlandı: Claude Code (Claude masaüstü uygulamasının **Code** sekmesi ya da terminal), Codex, Antigravity, Copilot CLI, Cursor (yeni adı Grok Build), OpenCode ve [yirmi kadar araç daha](../brain/SETUP.md#tools). Şimdiye kadar Claude Code, Codex ve OpenCode'da, kısmen de Antigravity'de denendi. Claude, ChatGPT ya da Gemini uygulamasındaki normal sohbet bu klasörü okumaz.

## Neler söyleyebilirsin?

Araç bir şeyi yanlış yapınca her zamanki gibi söyle, yeniden gerekecek düzeltmeleri klasöre kaydeder ve nereye yazdığını söyler. Şunları da söyleyebilirsin:

- “Hakkımda ne biliyorsun? Nerede yazıyor?” Kayıtlı olanları listeler ve dosyaların adını verir.
- “O kuralın eski hâlini geri getir.” Değişen her kuralın eski hâli `history` klasöründe saklanır, yani değişikliği geri alabilirsin.
- “Şu kuralı ortak beynimden kalıcı olarak sil.” Kuralı ve `history` klasöründeki kopyalarını siler, geri dönüşü yoktur. Eski sohbetlerde, yedeklerde ve eşitlenen kopyalarda kalmış olabilir. Sildiğin bir şifreyse onu değiştir.
- “Bana özeti ver.” Son özetten beri ne kaydedildiğini gösterir, yanlış olanı geri alırsın. Haftada bir, bir cevabın sonunda özet isteyip istemediğini sorar. “Özeti ayda bir ver” ya da “bir daha özet önerme” diyebilirsin.
- “Bekleyen işlerim neler?” Bütün projelerinde sırada ne olduğunu listeler.
- “Ortak beynimi gözden geçir.” Birbiriyle çelişen, eskimiş, belirsiz ya da tehlikeli kuralları arar, sen onaylamadan hiçbirini değiştirmez.
- “Bana sormadan neleri yapabilirsin?” Sınırları tek mesajda belirlersin. Silmek, göndermek, para harcamak ve yayınlamak için kural hep “önce sor” olarak kalır. Bu bir kilit değil, araca verilen yazılı bir talimattır, o yüzden aracın kendi onay sorularını da açık bırak.
- “Bu afişi beğendim.” Neyi beğendiğini kaydeder. Bunlar zamanla varsayılan stilin olur, bir projede başka bir stil istersen söylemen yeter.
- “Yaptığın işi kontrol et.” Biten işi istediklerinle tek tek karşılaştırır ve yanlışları düzeltir. Bunu yalnız sen isteyince ya da adını verdiğin iş türlerinde yapar.
- “Bunu sıkı bir kontrolden geçir.” Aracın bu işte yer almamış bir yardımcısı ortaya çıkan işi inceler ve hata arar. Yardımcısı olmayan araç bunu kendisi yapar.
- “C:/Users/you/Notes klasöründeki notlarımı ortak beynime bağla.” Zaten tuttuğun notlar içindir, örneğin bir Obsidian kasası. Notlar yerinde kalır. Araçlar bir iş için gerektiğinde doğru notu açar, seninle ilgili yeni bilgileri de o nota ekleyebilir. Bağlamadan önce hangi notların özel olduğunu sana sorar. Sana cevap vermek için gerekirse onları da açabilir.
- “Ortak beynimi güncelle.” Yenilikleri gösterir ve uygulamadan önce sorar. Yalnız adı büyük harfle yazılan dosyalar (`START.md` gibi) yenilenir, ötekiler yerinde kalır.
- “Ortak beynimin bağlantısını kes.” Aracın ayarlarına eklediği satırları çıkarır, klasör yerinde kalır. Bunu her araçta ayrı ayrı söyle.

Aynı soruya üç ayrı sohbette aynı cevabı verirsen araç bunu kural yapar ve bir daha sormaz. İzinler bu yolla kurala dönüşmez. Küçük yapay zekâ modelleri saymayı sık sık unutur.

Araçların uyduğu metinleri kurulumdan önce okuyabilirsin (İngilizce): [Kaydetme](../brain/SAVE.md), [Bakım](../brain/CARE.md), [Kurulum](../brain/SETUP.md).

## Başla

Bu araçlardan birinde, herhangi bir proje klasöründe yeni bir sohbet aç. [İngilizce sayfadaki kurulum metnini](../README.md#start) kopyalayıp yapıştır. Bu metin araçtan `brain` klasörünü GitHub'dan kullanıcı klasörüne kopyalamasını, aynı adda bir klasör varsa durup sana sormasını, sonra da `SETUP.md` dosyasındaki adımları izlemesini ister. Göndermeden önce altına, seninle Türkçe konuşmasını isteyen şu cümleyi ekle:

```text
Speak Turkish with me.
```

1. Araç, klasörü kopyalar. Klasörü her sohbette okuyup çoğu zaman sormadan içine yazabilmek için kendi ayarlarına eklemek istediği satırları gösterir. Sen onaylamadan ayarlarına dokunmaz.
2. Kendi hafızasında ve ona yazdığın talimatlarda bulduğu kurallardan en fazla beşini kaydetmeyi önerebilir ve her birini nerede bulduğunu söyler. Hangilerinin kaydedileceğini sen seçersin, hiçbirini seçmeyebilirsin de.
3. Sıradaki aracın için tek bir cümle verir. O cümleyi öteki araca yapıştırırsın, ikisi de aynı klasörü kullanır.

Sonra yeni bir sohbet aç. Önceden açık olan sohbetler klasörü henüz bilmez.

## Güvenmeden önce

- Klasördeki dosyalar kısa ve İngilizcedir. Araçlar bunlara uyacak, o yüzden önce kendin oku ya da çevirtip oku.
- Bir aracın okuduğu her şey, sohbetlerin gibi, o aracı yapan şirkete gider. Şifrelerini ve araçlarının hepsinin bilmesini istemediğin şeyleri klasöre yazma.
- Bağlı her araç klasörün tamamını okuyabilir ve değiştirebilir.
- Araç, internette okuduğu bir şeyi senin isteğin sanıp kaydedebilir. Kaydettiği ya da değiştirdiği her kuralı sana söylemesi gerekir, o satırı oku. Henüz kural olmayan cevapları ve tahminleri ise haber vermeden `noticed.md` dosyasına yazar. Tuhaf davranırsa uyduğu kuralı olduğu gibi yazmasını iste.
- Araçlar yazılı kurallara iyi uyar ama onları buna zorlayan bir şey yoktur.

Windows'ta Claude Code, Codex ve OpenCode ile denendi. Antigravity ile yalnız bir kısmı denendi. En yeni özellikler çoğunlukla Claude Code ile, birer kez de Codex ve OpenCode ile denendi. Öteki araçların kurulum satırları kendi belgelerinden alındı. O araçları, macOS'i ve Linux'u henüz denemedik. OpenCode'da yalnız günlük kullanımı denedik, kurulumu denemedik. Codex'te kurulumun yalnız bir kısmını denedik. Bütün sonuçlar: [Evidence](evidence.md) (İngilizce). Benzer projelerden farkı: [Comparison](comparison.md) (İngilizce).

One Braincell bağımsız bir projedir. Adı geçen araçların şirketleri bu projeyi yapmadı ve desteklemiyor. Resimdeki adam bilinen bir internet şakasından alınmıştır, bize ait değildir.
