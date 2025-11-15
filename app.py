from flask import Flask, render_template, request, session, redirect, url_for
import os

app = Flask(__name__)

# ÖNEMLİ: Secret Key, oturum çerezlerinin güvenliği için KRİTİKTİR.
# Session Fixation riskini azaltmak için, gerçek uygulamada bu rastgele üretilmelidir.
app.secret_key = 'cok_gizli_ve_uzun_bir_anahtar_burada_olmali_lab_icin_sabit'

# Oturum Cookie'si Güvenlik Ayarları (Güvenli Akışın bir parçası)
# Localhost üzerinde HTTPS olmadığından SECURE ayarı KAPALI tutulmuştur.
app.config['SESSION_COOKIE_HTTPONLY'] = True  # XSS saldırılarına karşı koruma sağlar
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax' # CSRF koruması sağlar

# --- Rotalar ---

@app.route('/')
def index():
    """Ana Sayfa: Oturum durumunu gösterir ve giriş formunu içerir."""
    username = session.get('user')
    return render_template('index.html', username=username)

# 1. Zafiyetli Login Rotası (Session Fixation'ı göstermek için)
@app.route('/login', methods=['POST'])
def login_vulnerable():
    """
    Zafiyet: Giriş başarılı olduktan sonra Session ID yenilenmiyor.
    Saldırganın sabitlediği ID (login öncesi) geçerli kalıyor.
    """
    username = request.form.get('username')
    
    # Gerçek bir kimlik doğrulama simülasyonu
    if username and username.strip():
        # Oturumun oluşturulduğu/güncellendiği nokta.
        # session ID yenilenmediği için zafiyet mevcuttur.
        session["user"] = username
        print(f"Zafiyetli Giriş Başarılı: Kullanıcı {username}. Session ID yenilenmedi.")
        return redirect(url_for('index'))

    return redirect(url_for('index'))

# 2. Güvenli Login Rotası (Session Regeneration'ı uygulamak için)
@app.route('/secure_login', methods=['POST'])
def login_secure():
    """
    Güvenli Çözüm: Login başarılı olduktan sonra Session Regeneration yapılır.
    Mevcut oturum temizlenir, böylece eski Session ID geçersiz olur.
    """
    username = request.form.get('username')
    
    # Gerçek bir kimlik doğrulama simülasyonu
    if username and username.strip():
        
        # --- KRİTİK ADIM: SESSION REGENERATION ---
        session.clear() 
        
        # Yeni oturuma kullanıcı bilgilerini yaz.
        session["user"] = username
        print(f"Güvenli Giriş Başarılı: Kullanıcı {username}. Session ID başarıyla yenilendi.")
        return redirect(url_for('index'))

    return redirect(url_for('index'))


@app.route('/logout')
def logout():
    """Oturumu sonlandırma."""
    session.clear()
    print("Çıkış Yapıldı. Oturum Temizlendi.")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)