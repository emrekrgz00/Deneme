import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest

# 1. Veriyi Yükleme
file_name = "Analiz.xlsx" 
df = pd.read_excel(file_name)

# 2. Kimlik Oluşturma
df['UNIQUE_KEY'] = df['MATERIAL'].astype(str) + " | " + df['RENKADI'].fillna('Standart').astype(str)

# 3. Pivot ve Karşılaştırma
pivot_df = df.pivot_table(index='UNIQUE_KEY', columns='PERIOD', values='PIYASAFIYAT').reset_index()
p1, p2 = 20260101, 20260102
pivot_df = pivot_df.dropna(subset=[p1, p2])

# 4. Artış Oranı
pivot_df['ARTIS_ORANI'] = (pivot_df[p2] - pivot_df[p1]) / pivot_df[p1]

# 5. ML Modeli (Her iki uçtaki %5'i yakalar)
model = IsolationForest(contamination=0.05, random_state=42)
pivot_df['ANOMALI_SKOR'] = model.fit_predict(pivot_df[['ARTIS_ORANI']])

# 6. Detaylı Etiketleme (Düşüş mü Artış mı?)
def etiketle(row):
    if row['ANOMALI_SKOR'] == -1:
        return "ASIRI ARTIS" if row['ARTIS_ORANI'] > 0 else "ASIRI DUSUS"
    return "NORMAL"

pivot_df['DURUM'] = pivot_df.apply(etiketle, axis=1)

# --- 7. GELİŞMİŞ GÖRSELLEŞTİRME ---
plt.figure(figsize=(14, 7))

# Renk paleti: Düşüşler Turuncu, Artışlar Kırmızı, Normal Mavi
palette = {'NORMAL': '#3498db', 'ASIRI ARTIS': '#e74c3c', 'ASIRI DUSUS': '#f39c12'}

sns.scatterplot(data=pivot_df, 
                x=pivot_df.index, 
                y='ARTIS_ORANI', 
                hue='DURUM', 
                palette=palette,
                s=120, 
                edgecolor='black',
                alpha=0.8)

plt.axhline(0, color='black', linestyle='-', linewidth=1.5) # Sabit fiyat çizgisi
plt.title(f'Çift Yönlü Fiyat Anomalisi Analizi ({p1} - {p2})', fontsize=15)
plt.ylabel('Değişim Oranı (%100 = 1.0)', fontsize=12)
plt.xlabel('Ürünler', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(title='Analiz Sonucu')

plt.tight_layout()
plt.savefig("cift_yonlu_anomali.png")
plt.show()

# Excel'e aktarırken en risklileri (hem en üst hem en alt) başa alalım
final_report = pivot_df.reindex(pivot_df.ARTIS_ORANI.abs().sort_values(ascending=False).index)
final_report.to_excel("fiyat_analiz_sonuc_detayli.xlsx", index=False)