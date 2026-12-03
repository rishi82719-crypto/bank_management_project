import json
import os
import random
import string
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import streamlit as st


# ==========================================
# BACKEND: Bank Management Class
# ==========================================
class Bank:
    database = "data.json"

    @classmethod
    def load_data(cls):
        if not os.path.exists(cls.database):
            return []
        try:
            with open(cls.database, "r", encoding="utf-8") as fs:
                content = fs.read().strip()
                return json.loads(content) if content else []
        except (json.JSONDecodeError, OSError):
            return []

    @classmethod
    def save_data(cls, data):
        with open(cls.database, "w", encoding="utf-8") as fs:
            json.dump(data, fs, indent=4)

    @staticmethod
    def generate_account_no():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc_id = digits + alpha + special
        random.shuffle(acc_id)
        return "".join(acc_id)

    @classmethod
    def find_user(cls, data, account_no, pin):
        for user in data:
            if user["accountNo."] == account_no and str(user["pin"]) == str(pin):
                return user
        return None

    @classmethod
    def create_account(cls, name, age, contact, email, pin):
        if not name.strip() or not email.strip():
            return False, "Name and Email are required.", None
        if age < 18:
            return False, "Account holder must be at least 18 years old.", None
        if not (pin.isdigit() and len(pin) == 4):
            return False, "PIN must be exactly 4 numeric digits.", None
        if not contact.isdigit() or len(contact) < 7:
            return False, "Enter a valid numeric contact number.", None

        data = cls.load_data()
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": pin,
            "accountNo.": cls.generate_account_no(),
            "balance": 0,
        }
        data.append(info)
        cls.save_data(data)
        return True, "Bank account created successfully!", info

    @classmethod
    def deposit_money(cls, account_no, pin, amount):
        data = cls.load_data()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "Invalid account number or PIN.", None
        if amount <= 0:
            return False, "Deposit amount must be greater than Rs. 0.", None
        if amount > 10000:
            return False, "Maximum single deposit limit is Rs. 10,000.", None

        user["balance"] += int(amount)
        cls.save_data(data)
        return True, f"Rs. {int(amount):,} deposited successfully!", user

    @classmethod
    def withdraw_money(cls, account_no, pin, amount):
        data = cls.load_data()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "Invalid account number or PIN.", None
        if amount <= 0:
            return False, "Withdrawal amount must be greater than Rs. 0.", None
        if user["balance"] < amount:
            return False, "Insufficient funds in your account.", None

        user["balance"] -= int(amount)
        cls.save_data(data)
        return True, f"Rs. {int(amount):,} withdrawn successfully!", user

    @classmethod
    def get_details(cls, account_no, pin):
        data = cls.load_data()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "Invalid account number or PIN.", None
        return True, "Account verified.", user

    @classmethod
    def update_details(cls, account_no, old_pin, name, age, contact, email, new_pin):
        data = cls.load_data()
        user = cls.find_user(data, account_no, old_pin)
        if not user:
            return False, "Session expired or invalid credentials.", None
        if age < 18:
            return False, "Age cannot be below 18.", None
        if new_pin and not (new_pin.isdigit() and len(new_pin) == 4):
            return False, "New PIN must be exactly 4 numeric digits.", None
        if contact and not contact.isdigit():
            return False, "Contact number must contain only digits.", None

        if name.strip():
            user["name"] = name.strip()
        if email.strip():
            user["email"] = email.strip()
        if contact.strip():
            user["contact"] = int(contact.strip())
        if new_pin.strip():
            user["pin"] = new_pin.strip()
        user["age"] = int(age)

        cls.save_data(data)
        return True, "Account details updated successfully!", user

    @classmethod
    def delete_user(cls, account_no, pin):
        data = cls.load_data()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "Invalid account number or PIN."

        data.remove(user)
        cls.save_data(data)
        return True, "Account permanently deleted."


# ==========================================
# 3D IMAGE GENERATORS (Pure Python + Pillow)
# ==========================================
def load_font(size):
    font_candidates = [
        "arialbd.ttf",
        "arial.ttf",
        "DejaVuSans-Bold.ttf",
        "DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in font_candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def make_gradient_rect(width, height, start_rgb, end_rgb):
    """Creates a smooth diagonal 3D lighting gradient."""
    small_w, small_h = 64, 36
    grad = Image.new("RGBA", (small_w, small_h))
    pixels = []
    for y in range(small_h):
        for x in range(small_w):
            t = (x / max(small_w - 1, 1)) * 0.65 + (y / max(small_h - 1, 1)) * 0.35
            r = int(start_rgb[0] + (end_rgb[0] - start_rgb[0]) * t)
            g = int(start_rgb[1] + (end_rgb[1] - start_rgb[1]) * t)
            b = int(start_rgb[2] + (end_rgb[2] - start_rgb[2]) * t)
            pixels.append((r, g, b, 255))
    grad.putdata(pixels)
    resample = getattr(Image, "Resampling", Image).BILINEAR
    return grad.resize((width, height), resample)


def draw_3d_coin(draw, cx, cy, rx=34, ry=14, height=14):
    """Draws a shaded 3D isometric gold coin."""
    draw.ellipse([cx - rx, cy - ry + height, cx + rx, cy + ry + height], fill=(161, 98, 7, 255))
    draw.rectangle([cx - rx, cy, cx + rx, cy + height], fill=(202, 138, 4, 255))
    draw.ellipse(
        [cx - rx, cy - ry, cx + rx, cy + ry],
        fill=(250, 204, 21, 255),
        outline=(254, 240, 138, 255),
        width=2,
    )
    draw.ellipse(
        [cx - rx + 8, cy - ry + 4, cx + rx - 8, cy + ry - 4],
        outline=(217, 119, 6, 255),
        width=2,
    )


@st.cache_data
def create_3d_vault_banner():
    """Generates a 3D isometric floating bank vault & coins hero image."""
    W, H = 1200, 290
    base = Image.new("RGBA", (W, H), (11, 17, 32, 255))

    # Ambient 3D neon glow backdrop
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse([70, 10, 410, 270], fill=(56, 189, 248, 85))
    gdraw.ellipse([820, -40, 1220, 260], fill=(168, 85, 247, 80))
    gdraw.ellipse([420, 110, 760, 320], fill=(16, 185, 129, 55))
    glow = glow.filter(ImageFilter.GaussianBlur(45))
    base = Image.alpha_composite(base, glow)

    # Floating floor shadow beneath 3D vault & coins
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.ellipse([115, 222, 315, 266], fill=(0, 0, 0, 170))
    sdraw.ellipse([300, 228, 395, 258], fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    base = Image.alpha_composite(base, shadow)

    # Isometric 3D Bank Vault Cube
    art = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(art)
    cx, cy = 215, 130

    top_face = [(cx, cy - 75), (cx + 82, cy - 34), (cx, cy + 8), (cx - 82, cy - 34)]
    left_face = [(cx - 82, cy - 34), (cx, cy + 8), (cx, cy + 92), (cx - 82, cy + 50)]
    right_face = [(cx + 82, cy - 34), (cx, cy + 8), (cx, cy + 92), (cx + 82, cy + 50)]

    draw.polygon(top_face, fill=(96, 165, 250, 255), outline=(191, 219, 254, 255))
    draw.polygon(left_face, fill=(37, 99, 235, 255), outline=(147, 197, 253, 255))
    draw.polygon(right_face, fill=(23, 37, 84, 255), outline=(96, 165, 250, 255))

    # 3D Vault Dial on the right face
    dx, dy = cx + 41, cy + 32
    draw.ellipse([dx - 24, dy - 28, dx + 24, dy + 28], fill=(30, 58, 138, 255), outline=(125, 211, 252, 255), width=3)
    draw.ellipse([dx - 11, dy - 13, dx + 11, dy + 13], fill=(56, 189, 248, 255), outline=(224, 242, 254, 255), width=2)
    draw.line([(dx - 20, dy), (dx + 20, dy)], fill=(224, 242, 254, 255), width=2)
    draw.line([(dx, dy - 22), (dx, dy + 22)], fill=(224, 242, 254, 255), width=2)

    # Stacked 3D Gold Coins
    draw_3d_coin(draw, 345, 212)
    draw_3d_coin(draw, 345, 194)
    draw_3d_coin(draw, 345, 176)

    # Glossy border frame
    draw.rounded_rectangle([8, 8, W - 8, H - 8], radius=24, outline=(148, 163, 184, 70), width=2)

    # 3D Drop-Shadowed Banner Typography
    f_title = load_font(54)
    f_sub = load_font(22)
    f_tag = load_font(17)

    title_text = "NEOVAULT 3D BANKING"
    draw.text((444, 74), title_text, font=f_title, fill=(0, 0, 0, 170))
    draw.text((440, 70), title_text, font=f_title, fill=(248, 250, 252, 255))

    draw.text(
        (442, 142),
        "Pure Streamlit Interface  |  Dynamic 3D Card & Vault Renderer",
        font=f_sub,
        fill=(148, 163, 184, 255),
    )

    # 3D Pill Badge
    draw.rounded_rectangle([442, 188, 695, 226], radius=18, fill=(30, 41, 59, 220), outline=(56, 189, 248, 180), width=2)
    draw.ellipse([460, 200, 474, 214], fill=(52, 211, 153, 255))
    draw.text((484, 197), "SECURE JSON VAULT", font=f_tag, fill=(226, 232, 240, 255))

    return Image.alpha_composite(base, art)


def create_3d_card_image(name, account_no, balance):
    """Generates a 3D-extruded virtual platinum debit card PNG."""
    W, H = 860, 500
    base = Image.new("RGBA", (W, H), (11, 17, 32, 255))

    # 3D Ambient Lighting Orbs
    aura = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    adraw = ImageDraw.Draw(aura)
    adraw.ellipse([480, 10, 840, 340], fill=(56, 189, 248, 95))
    adraw.ellipse([20, 170, 390, 480], fill=(168, 85, 247, 90))
    aura = aura.filter(ImageFilter.GaussianBlur(48))
    base = Image.alpha_composite(base, aura)

    # Soft Floating Floor Shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([96, 86, 788, 446], radius=36, fill=(0, 0, 0, 195))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    base = Image.alpha_composite(base, shadow)

    # 3D Physical Extrusion Layers (Card Thickness)
    x0, y0, x1, y1 = 80, 55, 760, 415
    card_w, card_h = x1 - x0, y1 - y0
    extrude = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    edraw = ImageDraw.Draw(extrude)
    depth = 14
    for d in range(depth, 0, -1):
        shade = 22 + int((depth - d) * 3.5)
        edge_color = (shade, shade + 24, shade + 68, 255)
        edraw.rounded_rectangle(
            [x0 + d, y0 + d, x1 + d, y1 + d],
            radius=34,
            fill=edge_color,
        )
    base = Image.alpha_composite(base, extrude)

    # Gradient Card Front Face clipped to rounded rectangle
    face_grad = make_gradient_rect(card_w, card_h, (30, 58, 138), (15, 23, 42))
    face_overlay = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(face_overlay)

    # Glossy 3D glass shine across top-left diagonal
    fdraw.polygon([(0, 0), (390, 0), (190, card_h), (0, card_h)], fill=(255, 255, 255, 22))
    fdraw.ellipse([430, -90, 740, 210], fill=(56, 189, 248, 45))
    fdraw.ellipse([-80, 200, 240, 440], fill=(168, 85, 247, 45))
    face_combined = Image.alpha_composite(face_grad, face_overlay)

    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w, card_h], radius=34, fill=255)
    base.paste(face_combined, (x0, y0), mask)

    # Specular 3D Rim Highlight & Details
    details = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(details)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=34, outline=(186, 230, 253, 145), width=2)

    # Raised 3D Gold EMV Chip
    cx0, cy0, cx1, cy1 = x0 + 46, y0 + 102, x0 + 126, y0 + 162
    draw.rounded_rectangle([cx0 + 4, cy0 + 5, cx1 + 4, cy1 + 5], radius=12, fill=(0, 0, 0, 120))
    draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=12, fill=(234, 179, 8, 255), outline=(254, 240, 138, 255), width=2)
    draw.line([(cx0 + 26, cy0), (cx0 + 26, cy1)], fill=(161, 98, 7, 200), width=2)
    draw.line([(cx0 + 54, cy0), (cx0 + 54, cy1)], fill=(161, 98, 7, 200), width=2)
    draw.line([(cx0, cy0 + 30), (cx1, cy0 + 30)], fill=(161, 98, 7, 200), width=2)

    # Contactless Wireless Waves (Top Right)
    wx, wy = x1 - 80, y0 + 52
    for r in (14, 24, 34):
        draw.arc([wx - r, wy - r, wx + r, wy + r], start=310, end=50, fill=(186, 230, 253, 210), width=3)

    # Card Typography with Embossed 3D Shadow
    f_brand = load_font(24)
    f_label = load_font(16)
    f_bal = load_font(46)
    f_acc = load_font(26)
    f_holder = load_font(22)

    draw.text((x0 + 46, y0 + 38), "NEOVAULT PLATINUM", font=f_brand, fill=(226, 232, 240, 255))

    # Balance Block
    bal_text = f"Rs. {int(balance):,}"
    draw.text((x0 + 158, y0 + 96), "AVAILABLE BALANCE", font=f_label, fill=(148, 163, 184, 255))
    draw.text((x0 + 161, y0 + 123), bal_text, font=f_bal, fill=(0, 0, 0, 175))
    draw.text((x0 + 158, y0 + 120), bal_text, font=f_bal, fill=(255, 255, 255, 255))

    # Account Number Block
    acc_text = f"ACC  |  {account_no}"
    draw.text((x0 + 48, y0 + 224), acc_text, font=f_acc, fill=(0, 0, 0, 150))
    draw.text((x0 + 46, y0 + 222), acc_text, font=f_acc, fill=(125, 211, 252, 255))

    # Footer: Holder & Active Indicator
    clean_name = (str(name).strip() or "YOUR NAME").upper()[:24]
    draw.text((x0 + 46, y0 + 280), "CARD HOLDER", font=f_label, fill=(148, 163, 184, 255))
    draw.text((x0 + 46, y0 + 302), clean_name, font=f_holder, fill=(248, 250, 252, 255))

    draw.ellipse([x1 - 138, y0 + 308, x1 - 124, y0 + 322], fill=(52, 211, 153, 255))
    draw.text((x1 - 116, y0 + 302), "ACTIVE", font=f_holder, fill=(167, 243, 208, 255))

    return Image.alpha_composite(base, details)


# ==========================================
# FRONTEND: Pure Streamlit UI
# ==========================================
st.set_page_config(
    page_title="NeoVault 3D Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

all_accounts = Bank.load_data()
total_balance = sum(int(acc.get("balance", 0)) for acc in all_accounts)
avg_balance = (total_balance // len(all_accounts)) if all_accounts else 0

# Sidebar Navigation & Custom 3D Image Option
with st.sidebar:
    st.title("🏦 NeoVault 3D")
    st.caption("Pure Streamlit + 3D Images")
    st.divider()

    page = st.radio(
        "Select Operation",
        [
            "✨ Create Account",
            "💳 Account Dashboard",
            "💰 Deposit Money",
            "💸 Withdraw Money",
            "🛠️ Update Details",
            "🗑️ Delete Account",
        ],
    )

    st.divider()
    with st.container(border=True):
        st.metric("Active Accounts", len(all_accounts))
    with st.container(border=True):
        st.metric("Vault Liquidity", f"₹{total_balance:,}")

    st.divider()
    custom_3d_img = st.file_uploader(
        "Optional: Upload Custom 3D Banner",
        type=["png", "jpg", "jpeg", "webp"],
        help="Upload your own 3D illustration to replace the default 3D vault banner.",
    )

# Top 3D Hero Image Banner (native st.image)
if custom_3d_img is not None:
    st.image(custom_3d_img, use_container_width=True)
else:
    st.image(create_3d_vault_banner(), use_container_width=True)

# Top KPI Summary Strip
k1, k2, k3 = st.columns(3)
with k1.container(border=True):
    st.metric("Registered Users", len(all_accounts))
with k2.container(border=True):
    st.metric("Total Vault Balance", f"₹{total_balance:,}")
with k3.container(border=True):
    st.metric("Average Balance", f"₹{avg_balance:,}")

st.divider()


# ==========================================
# PAGE 1: CREATE ACCOUNT
# ==========================================
if page == "✨ Create Account":
    col_form, col_preview = st.columns([1.1, 1.15], gap="large")

    with col_form:
        st.subheader("Open a New Account")
        with st.form("create_account_form"):
            name = st.text_input("Full Name", placeholder="e.g., Aarav Sharma")
            c1, c2 = st.columns(2)
            age = c1.number_input("Age (18+)", min_value=1, max_value=120, value=21, step=1)
            pin = c2.text_input("4-Digit PIN", type="password", max_chars=4, placeholder="••••")
            contact = st.text_input("Contact Number", placeholder="e.g., 9876543210")
            email = st.text_input("Email Address", placeholder="e.g., aarav@email.com")

            submitted = st.form_submit_button(
                "Create Account & Generate 3D Card",
                type="primary",
                use_container_width=True,
            )

    with col_preview:
        st.subheader("3D Virtual Card")
        if submitted:
            ok, msg, new_user = Bank.create_account(name, age, contact, email, pin)
            if ok:
                st.toast(msg, icon="🎉")
                st.balloons()
                st.success(msg)
                card_img = create_3d_card_image(
                    new_user["name"], new_user["accountNo."], new_user["balance"]
                )
                st.image(card_img, use_container_width=True)
                st.caption("Save your Account Number (click icon to copy):")
                st.code(new_user["accountNo."], language=None)
            else:
                st.error(msg)
                st.image(
                    create_3d_card_image(name or "YOUR NAME", "AUTO-GEN", 0),
                    use_container_width=True,
                )
        else:
            st.image(
                create_3d_card_image("YOUR NAME", "AUTO-GEN", 0),
                use_container_width=True,
            )


# ==========================================
# PAGE 2: ACCOUNT DASHBOARD (SHOW DETAILS)
# ==========================================
elif page == "💳 Account Dashboard":
    col_auth, col_view = st.columns([0.95, 1.3], gap="large")

    with col_auth:
        st.subheader("Verify Identity")
        with st.form("show_details_form"):
            acc_no = st.text_input("Account Number")
            pin = st.text_input("4-Digit PIN", type="password", max_chars=4)
            submitted = st.form_submit_button(
                "Load 3D Account Card",
                type="primary",
                use_container_width=True,
            )

    with col_view:
        st.subheader("Account Overview")
        if submitted:
            ok, msg, user = Bank.get_details(acc_no, pin)
            if ok:
                card_img = create_3d_card_image(
                    user["name"], user["accountNo."], user["balance"]
                )
                st.image(card_img, use_container_width=True)

                d1, d2, d3 = st.columns(3)
                with d1.container(border=True):
                    st.caption("Email")
                    st.markdown(f"**{user['email']}**")
                with d2.container(border=True):
                    st.caption("Contact")
                    st.markdown(f"**{user['contact']}**")
                with d3.container(border=True):
                    st.caption("Age")
                    st.markdown(f"**{user['age']} yrs**")
            else:
                st.error(msg)
        else:
            st.info("Enter your Account Number and PIN to render your live 3D debit card and details.")


# ==========================================
# PAGE 3: DEPOSIT MONEY
# ==========================================
elif page == "💰 Deposit Money":
    col_form, col_res = st.columns([1, 1.2], gap="large")

    with col_form:
        st.subheader("Deposit Funds")
        with st.form("deposit_form"):
            acc_no = st.text_input("Account Number")
            pin = st.text_input("4-Digit PIN", type="password", max_chars=4)
            amount = st.number_input(
                "Deposit Amount (₹1 – ₹10,000)",
                min_value=1,
                max_value=10000,
                value=500,
                step=100,
            )
            submitted = st.form_submit_button(
                "Deposit Money",
                type="primary",
                use_container_width=True,
            )

    with col_res:
        st.subheader("Updated 3D Card")
        if submitted:
            ok, msg, user = Bank.deposit_money(acc_no, pin, amount)
            if ok:
                st.toast(msg, icon="💰")
                st.success(msg)
                st.metric("New Balance", f"₹{user['balance']:,}", delta=f"+₹{int(amount):,}")
                st.image(
                    create_3d_card_image(user["name"], user["accountNo."], user["balance"]),
                    use_container_width=True,
                )
            else:
                st.error(msg)
        else:
            st.info("Single deposits support up to ₹10,000 per transaction.")


# ==========================================
# PAGE 4: WITHDRAW MONEY
# ==========================================
elif page == "💸 Withdraw Money":
    col_form, col_res = st.columns([1, 1.2], gap="large")

    with col_form:
        st.subheader("Withdraw Funds")
        with st.form("withdraw_form"):
            acc_no = st.text_input("Account Number")
            pin = st.text_input("4-Digit PIN", type="password", max_chars=4)
            amount = st.number_input("Withdrawal Amount (₹)", min_value=1, value=500, step=100)
            submitted = st.form_submit_button(
                "Withdraw Money",
                type="primary",
                use_container_width=True,
            )

    with col_res:
        st.subheader("Updated 3D Card")
        if submitted:
            ok, msg, user = Bank.withdraw_money(acc_no, pin, amount)
            if ok:
                st.toast(msg, icon="💸")
                st.success(msg)
                st.metric("Remaining Balance", f"₹{user['balance']:,}", delta=f"-₹{int(amount):,}")
                st.image(
                    create_3d_card_image(user["name"], user["accountNo."], user["balance"]),
                    use_container_width=True,
                )
            else:
                st.error(msg)
        else:
            st.info("Authenticate on the left to withdraw funds securely.")


# ==========================================
# PAGE 5: UPDATE DETAILS
# ==========================================
elif page == "🛠️ Update Details":
    st.subheader("Update Profile Information")

    if "edit_credentials" not in st.session_state:
        st.session_state.edit_credentials = None

    col_auth, col_edit = st.columns([1, 1.2], gap="large")

    with col_auth:
        with st.form("verify_edit_form"):
            st.markdown("**Step 1: Authenticate**")
            acc_no = st.text_input("Account Number")
            pin = st.text_input("Current 4-Digit PIN", type="password", max_chars=4)
            verify_btn = st.form_submit_button(
                "Load My Profile",
                type="primary",
                use_container_width=True,
            )

        if verify_btn:
            ok, msg, _ = Bank.get_details(acc_no, pin)
            if ok:
                st.session_state.edit_credentials = (acc_no, pin)
                st.success("Profile loaded! Edit your details on the right.")
            else:
                st.session_state.edit_credentials = None
                st.error(msg)

        if st.session_state.edit_credentials:
            if st.button("Cancel / Lock Profile", use_container_width=True):
                st.session_state.edit_credentials = None
                st.rerun()

    with col_edit:
        if st.session_state.edit_credentials:
            saved_acc, saved_pin = st.session_state.edit_credentials
            ok, _, current_user = Bank.get_details(saved_acc, saved_pin)
            if ok:
                with st.form("update_profile_form"):
                    st.markdown("**Step 2: Edit Fields** *(Account No. & Balance are locked)*")
                    new_name = st.text_input("Name", value=current_user["name"])
                    c1, c2 = st.columns(2)
                    new_age = c1.number_input("Age", min_value=18, max_value=120, value=int(current_user["age"]))
                    new_pin = c2.text_input("New 4-Digit PIN (optional)", type="password", max_chars=4)
                    new_contact = st.text_input("Contact Number", value=str(current_user["contact"]))
                    new_email = st.text_input("Email ID", value=current_user["email"])

                    save_btn = st.form_submit_button(
                        "Save Changes",
                        type="primary",
                        use_container_width=True,
                    )

                if save_btn:
                    upd_ok, upd_msg, updated_user = Bank.update_details(
                        saved_acc, saved_pin, new_name, new_age, new_contact, new_email, new_pin
                    )
                    if upd_ok:
                        st.toast(upd_msg, icon="✅")
                        st.success(upd_msg)
                        st.session_state.edit_credentials = None
                        st.image(
                            create_3d_card_image(
                                updated_user["name"],
                                updated_user["accountNo."],
                                updated_user["balance"],
                            ),
                            use_container_width=True,
                        )
                    else:
                        st.error(upd_msg)
        else:
            st.info("Authenticate in Step 1 to unlock your editable profile.")


# ==========================================
# PAGE 6: DELETE ACCOUNT
# ==========================================
elif page == "🗑️ Delete Account":
    st.subheader("Close & Remove Account")

    with st.container(border=True):
        st.warning("This action permanently deletes your account and cannot be undone.")

        with st.form("delete_account_form"):
            acc_no = st.text_input("Account Number")
            pin = st.text_input("4-Digit PIN", type="password", max_chars=4)
            confirm = st.checkbox("I confirm that I want to permanently delete this bank account.")
            delete_btn = st.form_submit_button(
                "Permanently Delete Account",
                type="primary",
                use_container_width=True,
            )

        if delete_btn:
            if not confirm:
                st.error("Please tick the confirmation checkbox before deleting.")
            else:
                ok, msg = Bank.delete_user(acc_no, pin)
                if ok:
                    st.toast(msg, icon="🗑️")
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)