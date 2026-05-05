import pandas as pd
import plotly.express as px
from sklearn.ensemble import IsolationForest

# 1. Veri Yükleme
file_name = "Analiz.xlsx" 
df = pd.read_excel(file_name)

# Kimlik oluşturma
df['UNIQUE_KEY'] = df['MATERIAL'].astype(str) + " | " + df['RENKADI'].fillna('Standart').astype(str)

# Pivot ve Temizlik
pivot_df = df.pivot_table(index=['UNIQUE_KEY', 'MATERIAL', 'RENKADI'], 
                          columns='PERIOD', 
                          values='PIYASAFIYAT').reset_index()

p1, p2 = 20260101, 20260102

# Hata Veren Kısım Düzeltmesi: Sütun isimlerini string yapıyoruz
pivot_df.columns = [str(col) for col in pivot_df.columns]
p1_str, p2_str = str(p1), str(p2)

pivot_df = pivot_df.dropna(subset=[p1_str, p2_str])

# 4. Değişim Oranı ve ML
pivot_df['ARTIS_ORANI'] = (pivot_df[p2_str] - pivot_df[p1_str]) / pivot_df[p1_str]
model = IsolationForest(contamination=0.05, random_state=42)
pivot_df['ANOMALI_SKOR'] = model.fit_predict(pivot_df[['ARTIS_ORANI']])

# Durum Belirleme
def durum_ata(row):
    if row['ANOMALI_SKOR'] == -1:
        return "ASIRI ARTIS" if row['ARTIS_ORANI'] > 0 else "ASIRI DUSUS"
    return "NORMAL"

pivot_df['DURUM'] = pivot_df.apply(durum_ata, axis=1)

# 2. İNTERAKTİF GRAFİK (Hata Giderilmiş Versiyon)
fig = px.scatter(pivot_df, 
                 x='UNIQUE_KEY', 
                 y='ARTIS_ORANI',
                 color='DURUM',
                 hover_name='UNIQUE_KEY', # Başlıkta ürün adı yazar
                 hover_data={
                     'UNIQUE_KEY': False, # Tekrar etmesin diye kapattık
                     'MATERIAL': True, 
                     'RENKADI': True, 
                     p1_str: ':.2f', 
                     p2_str: ':.2f', 
                     'ARTIS_ORANI': ':.2%'},
                 title=f"İnteraktif Fiyat Analizi: {p1} vs {p2}",
                 labels={'ARTIS_ORANI': 'Değişim Oranı', 'UNIQUE_KEY': 'Ürün Tanımı'},
                 color_discrete_map={'NORMAL': '#3498db', 'ASIRI ARTIS': '#e74c3c', 'ASIRI DUSUS': '#f39c12'})

fig.update_traces(marker=dict(size=12, line=dict(width=1, color='DarkSlateGrey')))
fig.add_hline(y=0, line_dash="dash", line_color="black")

# HTML Olarak Kaydet
fig.write_html("fiyat_analiz_interaktif.html")
print("Hata giderildi. 'fiyat_analiz_interaktif.html' dosyasını tarayıcınızda açabilirsiniz.")