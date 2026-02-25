import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os
warnings.filterwarnings('ignore')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ── Page config ─────────────────────────────────────────────────
st.set_page_config(
    page_title="E-Commerce Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ───────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .metric-card {
        background: white;
        border-radius: 10px;
        padding: 15px 20px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        text-align: center;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #2c3e50; }
    .metric-label { font-size: 0.85rem; color: #7f8c8d; margin-top: 4px; }
    h1 { color: #2c3e50; }
    .stSelectbox label, .stDateInput label { color: #2c3e50; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ── Load Data ────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE_DIR, "main_data.csv"), parse_dates=["order_purchase_timestamp"])
    rfm = pd.read_csv(os.path.join(BASE_DIR, "rfm_data.csv"))
    monthly = pd.read_csv(os.path.join(BASE_DIR, "monthly_data.csv"))
    return df, rfm, monthly

df, rfm, monthly = load_data()

# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/8/8f/Shopping-cart.png", width=60)
    st.title("🛒 E-Commerce Dashboard")
    st.markdown("**Dataset: E-Commerce Brazil**")
    st.markdown("---")

    st.subheader("🔎 Filter Data")

    # Date range
    min_date = df["order_purchase_timestamp"].min().date()
    max_date = df["order_purchase_timestamp"].max().date()

    date_range = st.date_input(
        "Rentang Tanggal Order",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Category filter
    all_cats = sorted(df["product_category_name_english"].dropna().unique())
    selected_cats = st.multiselect(
        "Kategori Produk",
        options=all_cats,
        default=[],
        placeholder="Pilih kategori (kosong = semua)"
    )

    # Review score filter
    score_range = st.slider("Rentang Review Score", 1, 5, (1, 5))

    st.markdown("---")
    st.caption("👤 Fathi Ananda Mas'ud")
    st.caption("📧 10220075@bsi.ac.id")

# ── Apply Filters ────────────────────────────────────────────────
df_filtered = df.copy()

if len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    df_filtered = df_filtered[
        (df_filtered["order_purchase_timestamp"] >= start) &
        (df_filtered["order_purchase_timestamp"] <= end)
    ]

if selected_cats:
    df_filtered = df_filtered[df_filtered["product_category_name_english"].isin(selected_cats)]

df_filtered = df_filtered[
    (df_filtered["review_score"] >= score_range[0]) &
    (df_filtered["review_score"] <= score_range[1])
]

# ── Header ───────────────────────────────────────────────────────
st.title("🛒 E-Commerce Analytics Dashboard")
st.markdown("**Analisis Data E-Commerce — Brazil 2016–2018**")
st.markdown("---")

# ── Metrics Row ──────────────────────────────────────────────────
col1, col2, col3, col4, col5 = st.columns(5)

total_orders = df_filtered["order_id"].nunique()
total_revenue = df_filtered["price"].sum()
avg_review = df_filtered["review_score"].mean()
avg_delivery = df_filtered["delivery_days"].mean()
on_time_pct = df_filtered["on_time"].mean() * 100 if "on_time" in df_filtered.columns else 0

col1.metric("📦 Total Order", f"{total_orders:,}")
col2.metric("💰 Total Revenue", f"R$ {total_revenue/1e6:.2f}M")
col3.metric("⭐ Avg Rating", f"{avg_review:.2f}/5.0")
col4.metric("🚚 Avg Delivery", f"{avg_delivery:.1f} hari")
col5.metric("✅ On-Time Rate", f"{on_time_pct:.1f}%")

st.markdown("---")

# ══════════════════════════════════════════════════════════════════
# TAB LAYOUT
# ══════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "📦 Kategori Produk",
    "🚚 Pengiriman & Rating",
    "📈 Tren Pendapatan",
    "👥 Segmentasi Pelanggan (RFM)"
])

# ── TAB 1: Kategori Produk ───────────────────────────────────────
with tab1:
    st.subheader("📦 Pertanyaan 1: Kategori Produk Terlaris")
    st.markdown(
        "Kategori apa yang mendominasi volume penjualan dan menghasilkan revenue tertinggi?"
    )

    n_top = st.slider("Tampilkan Top N Kategori", 5, 20, 10, key="n_top")

    col_a, col_b = st.columns(2)

    # By order count
    top_by_orders = (
        df_filtered.groupby("product_category_name_english")
        .agg(total_orders=("order_id", "nunique"), total_revenue=("price", "sum"))
        .sort_values("total_orders", ascending=False)
        .head(n_top)
        .reset_index()
    )

    with col_a:
        fig, ax = plt.subplots(figsize=(8, max(5, n_top * 0.45)))
        palette = sns.color_palette("Blues_r", n_colors=n_top)
        bars = ax.barh(
            top_by_orders["product_category_name_english"][::-1],
            top_by_orders["total_orders"][::-1],
            color=palette, edgecolor="white", linewidth=0.8
        )
        for bar in bars:
            w = bar.get_width()
            ax.text(w + max(top_by_orders["total_orders"]) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    f"{int(w):,}", va="center", ha="left", fontsize=8)
        ax.set_xlabel("Jumlah Order")
        ax.set_title(f"Top {n_top} Kategori\nBerdasarkan Jumlah Order", fontweight="bold")
        ax.set_xlim(0, top_by_orders["total_orders"].max() * 1.2)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    # By revenue
    top_by_rev = (
        df_filtered.groupby("product_category_name_english")["price"]
        .sum().sort_values(ascending=False).head(n_top).reset_index()
    )
    top_by_rev.columns = ["category", "revenue"]

    with col_b:
        fig2, ax2 = plt.subplots(figsize=(8, max(5, n_top * 0.45)))
        palette2 = sns.color_palette("Greens_r", n_colors=n_top)
        bars2 = ax2.barh(
            top_by_rev["category"][::-1],
            top_by_rev["revenue"][::-1],
            color=palette2, edgecolor="white", linewidth=0.8
        )
        for bar in bars2:
            w = bar.get_width()
            ax2.text(w + top_by_rev["revenue"].max() * 0.01,
                     bar.get_y() + bar.get_height() / 2,
                     f"R$ {w/1e6:.2f}M", va="center", ha="left", fontsize=8)
        ax2.set_xlabel("Total Revenue (BRL)")
        ax2.set_title(f"Top {n_top} Kategori\nBerdasarkan Total Revenue", fontweight="bold")
        ax2.set_xlim(0, top_by_rev["revenue"].max() * 1.25)
        ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"R$ {x/1e6:.1f}M"))
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig2)

    st.info(
        "💡 **Insight:** **Bed Bath Table** mendominasi jumlah order (9.177 order), "
        "namun dari sisi revenue **Health & Beauty** memimpin (R$ 1,22 juta). "
        "Strategi berbeda diperlukan: optimalkan stok **Bed Bath Table** untuk volume, "
        "dan kampanye promosi premium untuk **Health & Beauty** guna memaksimalkan pendapatan."
    )

    with st.expander("📊 Lihat Tabel Data Lengkap"):
        detail = (
            df_filtered.groupby("product_category_name_english")
            .agg(
                total_orders=("order_id", "nunique"),
                total_revenue=("price", "sum"),
                avg_price=("price", "mean"),
                avg_rating=("review_score", "mean")
            )
            .sort_values("total_orders", ascending=False)
            .reset_index()
        )
        detail.columns = ["Kategori", "Total Order", "Total Revenue (BRL)", "Avg Harga (BRL)", "Avg Rating"]
        detail["Total Revenue (BRL)"] = detail["Total Revenue (BRL)"].map("R$ {:,.0f}".format)
        detail["Avg Harga (BRL)"] = detail["Avg Harga (BRL)"].map("R$ {:,.2f}".format)
        detail["Avg Rating"] = detail["Avg Rating"].map("{:.2f}".format)
        st.dataframe(detail, use_container_width=True)

# ── TAB 2: Pengiriman & Rating ───────────────────────────────────
with tab2:
    st.subheader("🚚 Pertanyaan 2: Pengaruh Waktu Pengiriman terhadap Kepuasan Pelanggan")
    st.markdown(
        "Apakah pesanan yang tiba lebih cepat mendapatkan rating yang lebih tinggi?"
    )

    delivery_review = (
        df_filtered.groupby("delivery_bins", observed=True)
        .agg(
            avg_review=("review_score", "mean"),
            count=("order_id", "nunique"),
            pct_5star=("review_score", lambda x: (x == 5).mean() * 100),
            pct_1star=("review_score", lambda x: (x == 1).mean() * 100)
        )
        .reset_index()
    )

    col_a, col_b = st.columns(2)

    with col_a:
        fig, ax = plt.subplots(figsize=(8, 5))
        colors_del = ["#27ae60", "#2ecc71", "#f39c12", "#e67e22", "#e74c3c"]
        bars = ax.bar(
            delivery_review["delivery_bins"],
            delivery_review["avg_review"],
            color=colors_del[: len(delivery_review)],
            width=0.6, edgecolor="white", linewidth=1.5
        )
        ax.set_ylim(3.0, 5.2)
        ax.set_xlabel("Kelompok Waktu Pengiriman")
        ax.set_ylabel("Rata-rata Review Score")
        ax.set_title("Rata-rata Review Score\nper Kelompok Waktu Pengiriman", fontweight="bold")
        for bar, (_, row) in zip(bars, delivery_review.iterrows()):
            ax.text(
                bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
                f"{row['avg_review']:.2f}\n(n={int(row['count']):,})",
                ha="center", va="bottom", fontsize=9, fontweight="bold"
            )
        global_avg = df_filtered["review_score"].mean()
        ax.axhline(
            y=global_avg, color="navy", linestyle="--", linewidth=1.5, alpha=0.7,
            label=f"Avg global: {global_avg:.2f}"
        )
        ax.legend(fontsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with col_b:
        pivot = (
            df_filtered.groupby(["delivery_bins", "review_score"], observed=True)
            .size().reset_index(name="count")
        )
        if not pivot.empty:
            pivot_table = pivot.pivot(
                index="delivery_bins", columns="review_score", values="count"
            ).fillna(0)
            pivot_pct = pivot_table.div(pivot_table.sum(axis=1), axis=0) * 100

            fig2, ax2 = plt.subplots(figsize=(8, 5))
            sns.heatmap(
                pivot_pct, annot=True, fmt=".1f", cmap="RdYlGn",
                ax=ax2, linewidths=0.5, cbar_kws={"label": "% Pelanggan"},
                vmin=0, vmax=70
            )
            ax2.set_xlabel("Review Score (Bintang)")
            ax2.set_ylabel("Kelompok Waktu Pengiriman")
            ax2.set_title("Distribusi Review Score (%)\nper Kelompok Waktu Pengiriman", fontweight="bold")
            ax2.tick_params(axis="x", rotation=0)
            ax2.tick_params(axis="y", rotation=0)
            plt.tight_layout()
            st.pyplot(fig2)

    # Correlation
    corr = df_filtered["delivery_days"].corr(df_filtered["review_score"])
    col1, col2, col3 = st.columns(3)
    col1.metric("📉 Korelasi Delivery vs Rating", f"{corr:.4f}")
    col2.metric("⭐ % Bintang 5 (≤7 hari)", f"{delivery_review.iloc[0]['pct_5star']:.1f}%" if len(delivery_review) > 0 else "N/A")
    col3.metric("⭐ % Bintang 5 (>21 hari)", f"{delivery_review.iloc[-1]['pct_5star']:.1f}%" if len(delivery_review) > 0 else "N/A")

    st.warning(
        "⚠️ **Insight:** Korelasi negatif yang konsisten antara waktu pengiriman dan rating. "
        "Standar pengiriman ≤14 hari sangat direkomendasikan untuk menjaga kepuasan pelanggan."
    )

# ── TAB 3: Tren Pendapatan ───────────────────────────────────────
with tab3:
    st.subheader("📈 Pertanyaan 3: Tren Pendapatan Bulanan 2016–2018")
    st.markdown("Bagaimana pertumbuhan bisnis dari waktu ke waktu?")

    monthly_filtered = (
        df_filtered.groupby(df_filtered["order_purchase_timestamp"].dt.to_period("M"))
        .agg(revenue=("price", "sum"), n_orders=("order_id", "nunique"))
        .reset_index()
    )
    monthly_filtered["year_month_str"] = monthly_filtered["order_purchase_timestamp"].astype(str)
    monthly_filtered = monthly_filtered[monthly_filtered["year_month_str"] >= "2017-01"]

    if not monthly_filtered.empty:
        fig, ax = plt.subplots(figsize=(14, 5))
        x = range(len(monthly_filtered))
        ax.fill_between(x, monthly_filtered["revenue"], alpha=0.15, color="#3498db")
        ax.plot(x, monthly_filtered["revenue"], color="#2980b9", linewidth=2.5,
                marker="o", markersize=5, label="Revenue Bulanan")

        ax2_twin = ax.twinx()
        ax2_twin.bar(x, monthly_filtered["n_orders"], alpha=0.12, color="#95a5a6", label="Jumlah Order")
        ax2_twin.set_ylabel("Jumlah Order", fontsize=10, color="#7f8c8d")
        ax2_twin.tick_params(axis="y", colors="#7f8c8d")

        ax.set_xticks(x)
        ax.set_xticklabels(monthly_filtered["year_month_str"], rotation=45, ha="right", fontsize=8)
        ax.set_xlabel("Bulan")
        ax.set_ylabel("Total Revenue (BRL)")
        ax.set_title("Tren Pendapatan Bulanan E-Commerce (2017–2018)", fontsize=14, fontweight="bold")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"R$ {x/1e6:.1f}M"))

        if len(monthly_filtered) > 0:
            peak_idx = monthly_filtered["revenue"].idxmax()
            peak = monthly_filtered.loc[peak_idx]
            peak_x = list(monthly_filtered.index).index(peak_idx)
            ax.annotate(
                f"Puncak: R$ {peak['revenue']/1e6:.2f}M\n{peak['year_month_str']}",
                xy=(peak_x, peak["revenue"]),
                xytext=(max(0, peak_x - 4), peak["revenue"] * 0.85),
                arrowprops=dict(arrowstyle="->", color="red", lw=1.5),
                fontsize=10, color="red", fontweight="bold"
            )

        ax.spines["top"].set_visible(False)
        ax.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)

        col1, col2, col3 = st.columns(3)
        col1.metric("🏆 Bulan Terbaik", monthly_filtered.loc[monthly_filtered["revenue"].idxmax(), "year_month_str"])
        col2.metric("📈 Max Revenue", f"R$ {monthly_filtered['revenue'].max()/1e6:.2f}M")
        col3.metric("📊 Avg Revenue/Bulan", f"R$ {monthly_filtered['revenue'].mean()/1e6:.2f}M")

    st.success(
        "✅ **Insight:** Tren pertumbuhan konsisten sepanjang 2017–2018. "
        "Lonjakan November 2017 kemungkinan dipicu oleh event Black Friday."
    )

# ── TAB 4: RFM Segmentation ──────────────────────────────────────
with tab4:
    st.subheader("👥 Analisis Lanjutan: RFM Segmentation")
    st.markdown("""
    **RFM Analysis** mengelompokkan pelanggan berdasarkan 3 dimensi perilaku pembelian:
    - **R (Recency):** Berapa hari sejak pembelian terakhir
    - **F (Frequency):** Jumlah transaksi
    - **M (Monetary):** Total pengeluaran
    """)

    segment_colors = {
        "Champions": "#27ae60",
        "New Customers": "#3498db",
        "Potential Loyalist": "#9b59b6",
        "At Risk - High Value": "#f39c12",
        "At Risk": "#e67e22",
        "Lost Customers": "#e74c3c"
    }

    seg_counts = rfm["Segment"].value_counts().reset_index()
    seg_counts.columns = ["Segment", "Count"]

    col_a, col_b = st.columns(2)

    with col_a:
        fig, ax = plt.subplots(figsize=(8, 6))
        colors_list = [segment_colors.get(s, "#bdc3c7") for s in seg_counts["Segment"][::-1]]
        bars = ax.barh(
            seg_counts["Segment"][::-1],
            seg_counts["Count"][::-1],
            color=colors_list, edgecolor="white", linewidth=1
        )
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 200, bar.get_y() + bar.get_height() / 2,
                    f"{int(w):,} ({w/len(rfm)*100:.1f}%)",
                    va="center", ha="left", fontsize=9)
        ax.set_xlabel("Jumlah Pelanggan")
        ax.set_title("Distribusi Segmen Pelanggan\n(RFM Analysis)", fontweight="bold")
        ax.set_xlim(0, seg_counts["Count"].max() * 1.35)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"{int(x):,}"))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with col_b:
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        for seg, color in segment_colors.items():
            mask = rfm["Segment"] == seg
            if mask.sum() > 0:
                ax2.scatter(
                    rfm.loc[mask, "recency"], rfm.loc[mask, "monetary"],
                    c=color, label=seg, alpha=0.3, s=6
                )
        ax2.set_xlabel("Recency (hari sejak order terakhir)")
        ax2.set_ylabel("Monetary (Total Pengeluaran, BRL)")
        ax2.set_title("Peta Sebaran Pelanggan\nRecency vs Monetary", fontweight="bold")
        ax2.legend(loc="upper right", fontsize=8, markerscale=2.5, framealpha=0.8)
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f"R$ {x:,.0f}"))
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig2)

    # Segment stats
    st.markdown("#### 📋 Ringkasan per Segmen")
    seg_stats = (
        rfm.groupby("Segment")
        .agg(
            jumlah_pelanggan=("customer_id", "count"),
            avg_recency=("recency", "mean"),
            avg_monetary=("monetary", "mean")
        )
        .round(1)
        .reset_index()
    )
    seg_stats["% dari Total"] = (seg_stats["jumlah_pelanggan"] / len(rfm) * 100).round(1)
    seg_stats["avg_monetary"] = seg_stats["avg_monetary"].map("R$ {:,.1f}".format)
    seg_stats.columns = ["Segmen", "Jumlah Pelanggan", "Avg Recency (hari)", "Avg Monetary", "% dari Total"]
    st.dataframe(seg_stats.sort_values("Jumlah Pelanggan", ascending=False), use_container_width=True)

    st.info(
        "💡 **Key Insight:** Mayoritas pelanggan adalah **single-buyer** (hanya satu kali transaksi). "
        "Strategi utama yang perlu diterapkan adalah program **retensi dan repeat purchase** "
        "untuk mengkonversi New Customers menjadi Loyal/Champions."
    )

# ── Footer ───────────────────────────────────────────────────────
st.markdown("---")
st.caption("© Fathi Ananda Mas'ud | Proyek Analisis Data — Dicoding | Dataset: E-Commerce Brazil")
