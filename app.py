import json
from pathlib import Path
from datetime import datetime
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Kedai Kopi | POS",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = Path("transaksi_pos.json")
DISCOUNT_LIMIT = 100_000
DISCOUNT_RATE = 0.05

MENU = {
    "K001": {"nama": "Espresso", "kategori": "Kopi", "harga": 18000, "emoji": "☕"},
    "K002": {"nama": "Americano", "kategori": "Kopi", "harga": 22000, "emoji": "🧊"},
    "K003": {"nama": "Cappuccino", "kategori": "Kopi", "harga": 28000, "emoji": "🥛"},
    "K004": {"nama": "Cafe Latte", "kategori": "Kopi", "harga": 30000, "emoji": "☕"},
    "K005": {"nama": "Caramel Macchiato", "kategori": "Kopi", "harga": 35000, "emoji": "🍮"},
    "N001": {"nama": "Chocolate", "kategori": "Non-Kopi", "harga": 25000, "emoji": "🍫"},
    "N002": {"nama": "Matcha Latte", "kategori": "Non-Kopi", "harga": 28000, "emoji": "🍵"},
    "N003": {"nama": "Red Velvet", "kategori": "Non-Kopi", "harga": 27000, "emoji": "🍓"},
    "M001": {"nama": "French Fries", "kategori": "Makanan", "harga": 20000, "emoji": "🍟"},
    "M002": {"nama": "Chicken Sandwich", "kategori": "Makanan", "harga": 32000, "emoji": "🥪"},
    "M003": {"nama": "Butter Croissant", "kategori": "Makanan", "harga": 22000, "emoji": "🥐"},
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');
:root { --coffee:#6f4e37; --cream:#f7f1e9; }
.stApp { background: #f7f5f1; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px; }
h1,h2,h3 { font-family: 'Playfair Display', Georgia, serif; color:#30251f; }
p, label, div { font-family: 'DM Sans', sans-serif; }
.hero { background:linear-gradient(120deg,#2f211b,#79553c); padding:28px 32px; border-radius:18px; color:white; margin-bottom:22px; }
.hero h1 { color:white; margin:0; font-size:2.15rem; }
.hero p { color:#f0e5da; margin:8px 0 0 0; }
.metric-card { background:white; border:1px solid #eee5dc; padding:18px 20px; border-radius:15px; box-shadow:0 3px 14px rgba(54,36,23,.04); }
.metric-label { color:#85776d; font-size:.88rem; }
.metric-value { color:#3b2a20; font-size:1.55rem; font-weight:700; margin-top:5px; }
.product-card { background:white; border:1px solid #eadfd4; border-radius:15px; padding:16px; min-height:150px; }
.product-emoji { font-size:1.8rem; }
.product-name { color:#34251e; font-weight:700; font-size:1.02rem; margin-top:8px; }
.product-meta { color:#85776d; font-size:.82rem; }
.price { color:#805638; font-weight:700; margin-top:8px; }
div.stButton > button { border-radius:10px; border:1px solid #d7c4b2; }
div.stButton > button[kind="primary"] { background:#6f4e37; border-color:#6f4e37; }
section[data-testid="stSidebar"] { background:#efe7de; }
hr { border-color:#e9dfd5; }
</style>
""", unsafe_allow_html=True)

def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")

def load_transactions():
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_transactions(rows):
    DATA_FILE.write_text(
        json.dumps(rows, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

if "cart" not in st.session_state:
    st.session_state.cart = {}
if "transactions" not in st.session_state:
    st.session_state.transactions = load_transactions()
if "last_receipt" not in st.session_state:
    st.session_state.last_receipt = None
if "cashier" not in st.session_state:
    st.session_state.cashier = "Kasir"

def subtotal():
    return sum(item["harga"] * item["qty"] for item in st.session_state.cart.values())

def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )

def metric(label, value):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True
    )

with st.sidebar:
    st.markdown("## ☕ Kedai Kopi")
    st.caption("POINT OF SALE • SINGLE CASHIER")
    st.divider()
    page = st.radio(
        "NAVIGASI",
        ["Kasir", "Riwayat transaksi", "Laporan penjualan"],
        label_visibility="visible"
    )
    st.divider()
    st.session_state.cashier = st.text_input("Nama kasir", value=st.session_state.cashier)
    st.caption("Versi web dari program POS Python Praktikum Algoritma.")

if page == "Kasir":
    hero("Kasir Kedai Kopi", "Pilih menu, masukkan ke keranjang, lalu selesaikan pembayaran.")
    left, right = st.columns([1.55, 1], gap="large")

    with left:
        st.subheader("Daftar menu")
        category = st.selectbox("Kategori", ["Semua", "Kopi", "Non-Kopi", "Makanan"])
        search = st.text_input("Cari produk", placeholder="Ketik nama minuman atau makanan...")
        products = [
            (code, product) for code, product in MENU.items()
            if (category == "Semua" or product["kategori"] == category)
            and search.lower() in product["nama"].lower()
        ]
        cols = st.columns(3)
        for idx, (code, product) in enumerate(products):
            with cols[idx % 3]:
                st.markdown(
                    f'<div class="product-card"><div class="product-emoji">{product["emoji"]}</div>'
                    f'<div class="product-name">{product["nama"]}</div>'
                    f'<div class="product-meta">{product["kategori"]} • {code}</div>'
                    f'<div class="price">{rupiah(product["harga"])}</div></div>',
                    unsafe_allow_html=True
                )
                qty = st.number_input(
                    "Jumlah", min_value=1, max_value=99, value=1,
                    key=f"qty_{code}", label_visibility="collapsed"
                )
                if st.button("＋ Tambah", key=f"add_{code}", use_container_width=True):
                    if code in st.session_state.cart:
                        st.session_state.cart[code]["qty"] += int(qty)
                    else:
                        st.session_state.cart[code] = {
                            "nama": product["nama"],
                            "harga": product["harga"],
                            "qty": int(qty),
                        }
                    st.toast(f"{product['nama']} ditambahkan ke keranjang")
                    st.rerun()

    with right:
        st.subheader("🛒 Keranjang")
        if not st.session_state.cart:
            st.info("Keranjang masih kosong. Tambahkan produk dari daftar menu.")
        else:
            for code in list(st.session_state.cart.keys()):
                item = st.session_state.cart[code]
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"**{item['nama']}**  \n{rupiah(item['harga'])} × {item['qty']}")
                with c2:
                    if st.button("Hapus", key=f"del_{code}"):
                        del st.session_state.cart[code]
                        st.rerun()
                new_qty = st.number_input(
                    f"Jumlah {item['nama']}", min_value=1, max_value=99,
                    value=int(item["qty"]), key=f"cart_qty_{code}"
                )
                if int(new_qty) != item["qty"]:
                    st.session_state.cart[code]["qty"] = int(new_qty)
                    st.rerun()
                st.divider()

            sub = subtotal()
            discount = int(sub * DISCOUNT_RATE) if sub >= DISCOUNT_LIMIT else 0
            total = sub - discount
            st.markdown(f"Subtotal: **{rupiah(sub)}**")
            st.markdown(f"Diskon: **{rupiah(discount)}** " + ("(5%)" if discount else "(belum memenuhi minimum Rp100.000)"))
            st.markdown(f"### Total: {rupiah(total)}")

            with st.form("checkout_form"):
                cash = st.number_input("Uang pembayaran (Rp)", min_value=0, step=1000, value=int(total))
                confirm = st.form_submit_button("Proses pembayaran", type="primary", use_container_width=True)
                if confirm:
                    if cash < total:
                        st.error("Uang pembayaran kurang.")
                    else:
                        now = datetime.now()
                        rows = st.session_state.transactions
                        trx_no = len(rows) + 1
                        transaction = {
                            "id": f"TRX{now.strftime('%Y%m%d')}-{trx_no:04d}",
                            "tanggal": now.strftime("%d-%m-%Y %H:%M:%S"),
                            "kasir": st.session_state.cashier.strip() or "Kasir",
                            "items": [
                                {"kode": code, "nama": item["nama"], "harga": item["harga"], "qty": item["qty"]}
                                for code, item in st.session_state.cart.items()
                            ],
                            "subtotal": sub, "diskon": discount, "total": total,
                            "bayar": int(cash), "kembalian": int(cash) - total,
                        }
                        rows.append(transaction)
                        save_transactions(rows)
                        st.session_state.transactions = rows
                        st.session_state.last_receipt = transaction
                        st.session_state.cart = {}
                        st.success("Pembayaran berhasil dan transaksi tersimpan.")
                        st.rerun()

    if st.session_state.last_receipt:
        trx = st.session_state.last_receipt
        st.divider()
        st.subheader("Struk pembayaran terakhir")
        receipt_lines = [
            "KEDAI KOPI - STRUK PEMBAYARAN",
            f"No. Transaksi: {trx['id']}",
            f"Tanggal: {trx['tanggal']}",
            f"Kasir: {trx['kasir']}",
            "-" * 38,
        ]
        for item in trx["items"]:
            receipt_lines.append(f"{item['nama']} x{item['qty']} = {rupiah(item['harga'] * item['qty'])}")
        receipt_lines += [
            "-" * 38,
            f"Subtotal: {rupiah(trx['subtotal'])}",
            f"Diskon: {rupiah(trx['diskon'])}",
            f"TOTAL: {rupiah(trx['total'])}",
            f"Bayar: {rupiah(trx['bayar'])}",
            f"Kembalian: {rupiah(trx['kembalian'])}",
            "Terima kasih telah berkunjung!",
        ]
        receipt_text = "\n".join(receipt_lines)
        st.code(receipt_text)
        st.download_button(
            "⬇ Unduh struk (.txt)", data=receipt_text,
            file_name=f"struk_{trx['id']}.txt", mime="text/plain"
        )

elif page == "Riwayat transaksi":
    hero("Riwayat Transaksi", "Lihat transaksi yang sudah diselesaikan.")
    rows = st.session_state.transactions
    if not rows:
        st.info("Belum ada transaksi.")
    else:
        df = pd.DataFrame([{
            "ID Transaksi": t["id"], "Tanggal": t["tanggal"],
            "Kasir": t["kasir"], "Subtotal": t["subtotal"],
            "Diskon": t["diskon"], "Total": t["total"],
            "Bayar": t["bayar"], "Kembalian": t["kembalian"],
        } for t in rows])
        st.dataframe(df, use_container_width=True, hide_index=True)
        selected_id = st.selectbox("Lihat detail struk", [t["id"] for t in rows])
        selected = next(t for t in rows if t["id"] == selected_id)
        with st.expander("Detail transaksi", expanded=True):
            for item in selected["items"]:
                st.write(f"{item['nama']} × {item['qty']} — {rupiah(item['harga'] * item['qty'])}")
            st.write(f"**Total: {rupiah(selected['total'])}**")
        st.download_button(
            "Unduh data transaksi (JSON)",
            data=json.dumps(rows, ensure_ascii=False, indent=2),
            file_name="transaksi_pos.json",
            mime="application/json"
        )

else:
    hero("Laporan Penjualan", "Ringkasan transaksi dan pendapatan kedai kopi.")
    rows = st.session_state.transactions
    if not rows:
        st.info("Belum ada transaksi untuk dilaporkan.")
    else:
        count = len(rows)
        revenue = sum(t["total"] for t in rows)
        discounts = sum(t["diskon"] for t in rows)
        items_sold = sum(item["qty"] for t in rows for item in t["items"])
        c1, c2, c3, c4 = st.columns(4)
        with c1: metric("Jumlah transaksi", str(count))
        with c2: metric("Total item terjual", str(items_sold))
        with c3: metric("Total diskon", rupiah(discounts))
        with c4: metric("Pendapatan", rupiah(revenue))
        st.subheader("Rincian penjualan")
        product_totals = {}
        for trx in rows:
            for item in trx["items"]:
                product_totals[item["nama"]] = product_totals.get(item["nama"], 0) + item["qty"]
        product_df = pd.DataFrame(
            [{"Produk": name, "Jumlah terjual": qty} for name, qty in product_totals.items()]
        ).sort_values("Jumlah terjual", ascending=False)
        st.bar_chart(product_df.set_index("Produk"))
        sales_df = pd.DataFrame([{
            "ID Transaksi": t["id"], "Tanggal": t["tanggal"], "Total": t["total"]
        } for t in rows])
        st.dataframe(sales_df, use_container_width=True, hide_index=True)
        st.download_button(
            "Unduh laporan (CSV)",
            data=sales_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="laporan_penjualan.csv",
            mime="text/csv"
        )

st.caption("POS Kedai Kopi Mahasiswa • Untuk penggunaan satu kasir. Simpan cadangan data transaksi secara berkala.")
