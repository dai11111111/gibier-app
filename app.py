import streamlit as st
import folium
from streamlit_folium import st_folium
from folium import Element
from datetime import datetime

# --- 1. アプリの設定とデータ記憶の準備 ---
st.set_page_config(page_title="獣害対策プラットフォーム", layout="wide")
st.title("🐗 獣害対策・ジビエ活用プラットフォーム")

if 'reports' not in st.session_state:
    st.session_state['reports'] = []

# サイドバー：ユーザー切り替え
st.sidebar.header("ユーザー設定")
user_role = st.sidebar.selectbox(
    "あなたは誰ですか？",
    ["自治体担当者", "農家", "猟師", "ジビエ業者"]
)
st.sidebar.info(f"現在のモード: {user_role}")

# --- 2. 固定データ ---
traps = [
    {"id": "Trap-001", "lat": 35.1234, "lon": 135.6789, "status": "catch", "owner": "農家A"},
    {"id": "Trap-005", "lat": 35.1155, "lon": 135.6920, "status": "catch", "owner": "農家C"},
    {"id": "Trap-002", "lat": 35.1280, "lon": 135.6850, "status": "safe", "owner": "農家B"},
    {"id": "Trap-003", "lat": 35.1190, "lon": 135.6700, "status": "safe", "owner": "農家A"},
    {"id": "Trap-004", "lat": 35.1310, "lon": 135.6650, "status": "safe", "owner": "農家D"},
    {"id": "Trap-006", "lat": 35.1120, "lon": 135.6880, "status": "safe", "owner": "農家E"},
    {"id": "Trap-007", "lat": 35.1350, "lon": 135.6750, "status": "safe", "owner": "農家B"},
    {"id": "Trap-008", "lat": 35.1090, "lon": 135.6810, "status": "safe", "owner": "農家F"},
    {"id": "Trap-009", "lat": 35.1220, "lon": 135.6950, "status": "safe", "owner": "農家G"},
    {"id": "Trap-010", "lat": 35.1180, "lon": 135.6600, "status": "safe", "owner": "農家H"},
]

hunters = [
    {"id": "H-01", "lat": 35.1250, "lon": 135.6800, "name": "猟師 佐藤"},
    {"id": "H-02", "lat": 35.1150, "lon": 135.6600, "name": "猟師 田中"},
    {"id": "H-03", "lat": 35.1300, "lon": 135.6700, "name": "猟師 鈴木"},
    {"id": "H-04", "lat": 35.1080, "lon": 135.6900, "name": "猟師 高橋"},
    {"id": "H-05", "lat": 35.1200, "lon": 135.7000, "name": "猟師 山本"},
]

facilities = [
    {"id": "Fac-1", "lat": 35.1300, "lon": 135.6900, "name": "亀岡ジビエセンター", "accept": True},
    {"id": "Fac-2", "lat": 35.1050, "lon": 135.6550, "name": "丹波里山加工所", "accept": False},
    {"id": "Fac-3", "lat": 35.1400, "lon": 135.6800, "name": "京都洛西ミート", "accept": True},
]

# --- 3. 地図の作成 ---
# ★ここを変更しました： tiles="CartoDB positron" で白黒地図になります
m = folium.Map(location=[35.1200, 135.6800], zoom_start=13, tiles="CartoDB positron")

# 切り替え用レイヤー（等高線）
folium.TileLayer('OpenTopoMap', name='等高線 (地形図)').add_to(m)

# コントロール追加
folium.LayerControl().add_to(m)
folium.LatLngPopup().add_to(m)

# 凡例 (Legend) HTML
legend_html = """
<div style="
    position: fixed; 
    bottom: 20px; right: 20px; width: 140px; height: 130px; 
    border:2px solid grey; z-index:9999; font-size:14px;
    background-color:white; opacity: 0.9;
    padding: 10px; border-radius: 10px;
    box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
">
    <b>凡例 (Legend)</b><br>
    <div style="margin-top:5px;">
      <i class="fa fa-exclamation-triangle" style="color:red; width:20px; text-align:center;"></i> 捕獲検知<br>
      <i class="fa fa-check" style="color:green; width:20px; text-align:center;"></i> 監視中<br>
      <i class="fa fa-user" style="color:blue; width:20px; text-align:center;"></i> 猟師<br>
      <i class="fa fa-building" style="color:orange; width:20px; text-align:center;"></i> ジビエ施設
    </div>
</div>
"""
m.get_root().html.add_child(Element(legend_html))


# ピン配置
for trap in traps:
    color = "red" if trap["status"] == "catch" else "green"
    icon = "exclamation-triangle" if trap["status"] == "catch" else "check"
    folium.Marker(
        [trap["lat"], trap["lon"]],
        popup=f"{trap['owner']} (ID:{trap['id']})",
        icon=folium.Icon(color=color, icon=icon, prefix="fa")
    ).add_to(m)

if user_role in ["自治体担当者", "猟師"]:
    for hunter in hunters:
        folium.Marker(
            [hunter["lat"], hunter["lon"]],
            popup=hunter["name"],
            icon=folium.Icon(color="blue", icon="user", prefix="fa")
        ).add_to(m)

for fac in facilities:
    color = "orange" if fac["accept"] else "gray"
    folium.Marker(
        [fac["lat"], fac["lon"]],
        popup=fac["name"],
        icon=folium.Icon(color=color, icon="building", prefix="fa")
    ).add_to(m)


# --- 4. 画面レイアウト ---
col1, col2 = st.columns([3, 1])

with col1:
    st.subheader("🗺️ マップ")
    st.caption("デフォルトは白黒地図です。右上のアイコンで「等高線」に切り替え可能です。")
    st_folium(m, width="100%", height=600)

with col2:
    # --- A. 猟師モード ---
    if user_role == "猟師":
        st.subheader("📸 捕獲報告フォーム")
        st.info(f"現在、{len([t for t in traps if t['status']=='catch'])}箇所の罠が作動中")
        
        with st.form("hunter_report"):
            target_trap = st.selectbox("対象の罠", [t["id"] for t in traps if t["status"] == "catch"])
            
            c1, c2 = st.columns(2)
            with c1:
                species = st.selectbox("獣種", ["イノシシ", "シカ", "その他"])
                sex = st.radio("性別", ["オス", "メス"], horizontal=True)
            with c2:
                age = st.selectbox("成長区分", ["成獣", "幼獣", "不明"])
                weight = st.number_input("推定体重(kg)", min_value=0, value=30)

            photo = st.file_uploader("写真添付", type=['jpg', 'png'])
            
            if st.form_submit_button("ジビエ業者へ報告"):
                report_data = {
                    "time": datetime.now().strftime("%H:%M"),
                    "trap": target_trap,
                    "species": species,
                    "sex": sex,
                    "age": age,
                    "weight": weight,
                    "photo": photo,
                    "hunter": "猟師 佐藤"
                }
                st.session_state['reports'].append(report_data)
                st.success("報告を送信しました！")

    # --- B. ジビエ業者モード ---
    elif user_role == "ジビエ業者":
        st.subheader("📥 猟師からの搬入依頼")
        if len(st.session_state['reports']) > 0:
            st.info(f"{len(st.session_state['reports'])}件の報告が届いています")
            for i, report in enumerate(st.session_state['reports']):
                with st.container():
                    st.markdown(f"**案件 #{i+1}** （{report['time']}受信）")
                    st.write(f"📍 {report['trap']} / 👤 {report['hunter']}")
                    st.info(f"🐗 {report['species']} / {report['sex']} / {report['age']} / {report['weight']}kg")
                    
                    if report['photo']:
                        st.image(report['photo'], caption="現地写真", use_container_width=True)
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("受入承認", key=f"ok-{i}"):
                            st.success("受入を承認しました")
                    with col_b:
                        if st.button("受入拒否", key=f"ng-{i}"):
                            st.error("お断りしました")
                    st.markdown("---")
        else:
            st.write("現在、新しい搬入依頼はありません。")

    # --- C. 自治体・農家モード ---
    else:
        st.subheader("🔔 リアルタイム状況")
        
        caught_traps = [t for t in traps if t["status"] == "catch"]
        
        m_col1, m_col2 = st.columns(2)
        m_col1.metric("設置中の罠", f"{len(traps)}箇所")
        m_col2.metric("稼働猟師", f"{len(hunters)}名")
        
        st.markdown("---")

        if caught_traps:
            st.error(f"⚠️ {len(caught_traps)}件の罠が作動しています！")
            
            for t in caught_traps:
                with st.expander(f"🔴 {t['owner']} (ID:{t['id']})", expanded=True):
                    st.write(f"📍 座標: {t['lat']}, {t['lon']}")
                    
                    if user_role == "自治体担当者":
                        st.info("近くの猟師：佐藤、鈴木")
                        if st.button("一斉連絡する", key=t['id']):
                            st.success("→ 猟師へ出動要請 送信済")
                            st.success("→ 洛西ミートへ受入確認 送信済")
                    
                    elif user_role == "農家":
                        st.caption("自治体からの連絡をお待ちください")
        else:
            st.success("現在、異常のある罠はありません。")