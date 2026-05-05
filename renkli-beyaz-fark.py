import pandas as pd
import plotly.express as px

# 1. Veri Yükleme
file_name = "Analiz.xlsx"
df = pd.read_excel(file_name)

# 2. Renk Tipi Belirleme
df['RENK_TIPI'] = df['RENKADI'].apply(lambda x: 'BEYAZ' if 'BEYAZ' in str(x).upper() else 'RENKLI')

# 3. Malzeme ve Renk Tipi Bazında Pivot
# Burada her malzemenin beyaz ve renkli ortalama fiyatını yan yana getiriyoruz
mat_pivot = df.pivot_table(index=['MATERIAL', 'PERIOD'], 
                           columns='RENK_TIPI', 
                           values='PIYASAFIYAT', 
                           aggfunc='mean').reset_index()

# Sütun isimlerini temizle
mat_pivot.columns = [str(col) for col in mat_pivot.columns]

# 4. Sadece hem Beyaz hem Renkli seçeneği olan malzemeleri filtrele
# (Karşılaştırma yapabilmek için her iki tipin de fiyata sahip olması gerekir)
mat_pivot = mat_pivot.dropna(subset=['BEYAZ', 'RENKLI'])

# 5. Malzeme Bazlı Renk Primi Hesaplama (%)
mat_pivot['RENK_PRIMI_YUZDE'] = (mat_pivot['RENKLI'] - mat_pivot['BEYAZ']) / mat_pivot['BEYAZ']

# 6. İnteraktif Görselleştirme (Malzeme Bazlı Kıyaslama)
fig = px.bar(mat_pivot, 
             x='MATERIAL', 
             y='RENK_PRIMI_YUZDE', 
             color='RENK_PRIMI_YUZDE',
             facet_row='PERIOD', # Dönemleri alt alta kırılım olarak gösterir
             title="Malzeme Bazlı Renk Primi Analizi (Renkli vs Beyaz Farkı %)",
             labels={'RENK_PRIMI_YUZDE': 'Renk Primi (%)', 'MATERIAL': 'Malzeme Kodu'},
             color_continuous_scale='RdYlGn_r', # Artış arttıkça kırmızıya döner
             hover_data=['BEYAZ', 'RENKLI'])

fig.update_layout(height=800) # Grafik yüksekliğini ayarla
fig.write_html("malzeme_bazli_renk_primi.html")

print("Malzeme bazlı analiz tamamlandı. 'malzeme_bazli_renk_primi.html' dosyasını açabilirsiniz.")