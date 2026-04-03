# #!/usr/bin/env python3
# """
# seed_shop_db.py
#
# Create shop.db from given models and the pasted product table.
# Saves shop.db to the current working directory.
#
# Usage:
#     python3 seed_shop_db.py
# """
#
# from sqlalchemy import Integer, String, Text, Float, Boolean, ForeignKey
# from sqlalchemy.orm import relationship, Mapped, mapped_column, declarative_base, sessionmaker
# from sqlalchemy import create_engine
# from flask_sqlalchemy import SQLAlchemy
# import re
#
# # ----------------------------
# # CONFIG
# # ----------------------------
# DB_FILENAME = "shop.db"
# DB_URL = f"sqlite:///{DB_FILENAME}"
#
# # ----------------------------
# # Models (matching your provided definitions)
# # ----------------------------
# # We'll use SQLAlchemy core + ORM for portability.
# Base = declarative_base()
#
# from sqlalchemy.ext.declarative import DeclarativeMeta
#
# # Using SQLAlchemy ORM classes similar to your earlier style:
# from sqlalchemy import Column
#
# class Item(Base):
#     __tablename__ = "item"
#     id = Column(Integer, primary_key=True)
#     name = Column(String(1000), nullable=False)
#     img_url = Column(String(250))
#     category = Column(String(1000))
#
#     # relationships will be set later through backrefs in ORM mapping
#     # We'll use .variants and .user_cart attributes via relationship below
#
# class Variants(Base):
#     __tablename__ = "variants"
#     id = Column(Integer, primary_key=True)
#     color = Column(String(100))
#     size = Column(String(50))   # use string to support values like "28,31" or non-integers if any
#     price = Column(Integer)    # stored as integer cents-like (no decimals expected)
#     item_id = Column(Integer, ForeignKey("item.id"))
#
# class User(Base):
#     __tablename__ = "user"
#     id = Column(Integer, primary_key=True)
#     email = Column(String(100), unique=True)
#     password = Column(String(100))
#     name = Column(String(1000))
#
# class UserCart(Base):
#     __tablename__ = "user_cart"
#     id = Column(Integer, primary_key=True)
#     customer_id = Column(Integer, ForeignKey("user.id"))
#     item_id = Column(Integer, ForeignKey("item.id"))
#
# # create relationships using ORM mapper configuration with SQLAlchemy's registry style
# from sqlalchemy.orm import registry, relationship
#
# mapper_registry = registry()
#
# # Re-map with relationships (clean mapping)
# mapper_registry.map_imperatively(Item, Item.__table__, properties={
#     "variants": relationship(Variants, backref="items", cascade="all, delete-orphan"),
#     "user_cart": relationship(UserCart, backref="user_item")
# })
# mapper_registry.map_imperatively(Variants, Variants.__table__)
# mapper_registry.map_imperatively(User, User.__table__, properties={
#     "user_cart": relationship(UserCart, backref="customer")
# })
# mapper_registry.map_imperatively(UserCart, UserCart.__table__)
#
# # ----------------------------
# # Data: the table you provided (pasted)
# # ----------------------------
# RAW_DATA = """
# Id\tName\tPrice\tSize\tColour\timg_url\tCategory
# 1\tBurberry\t21,000\t28\tBrown\tIMG_9339.jpeg\tSandals
# 2\tMoschino\t21,000\t29\tBlack\tIMG_9340.jpeg\tSandals
# 3\tFashion sandals\t9,700\t24,25,26,27,28,29,30,31,32,33\tBlack, Pink, White\tIMG_9341.jpeg\tSandals
# 4\tMoschino sandals(brown sole)\t23,500\t35\tBlack\tIMG_9342.jpeg\tSandals
# 5\tBurberry slides\t21,000\t33\tBlack\tIMG_9343.jpeg\tSlides
# 6\tGucci slides\t21,000\t30\tBrown\tIMG_9344.jpeg\tSlides
# 7\tDolce&Gabbana\t25,000\t34\tBlue\tIMG_9345.jpeg\tSandals
# 8\tHAKI\t18,500\t24,25,26,27,28,29,30\tBlack\tIMG_9346.jpeg\tShoe
# 9\tLouis Vuitton\t15,500\t30\tWhite\tIMG_9347.jpeg\tShoe
# 10\tFashion\t20,500\t35,36,37,38,39,40\tBlack&white, Red&white, Pink\tIMG_9312.jpeg\tSneakers
# 11\tDior\t21,000\t32\tWhite\tIMG_9329.jpeg\tSandals
# 12\tGucci sandals\t23,000\t30\tAs seen in picture\tIMG_9332.jpeg\tSandals
# 13\tLouis Vuitton (multicolour)\t21,000\t32\tAs seen in picture\tIMG_9333.jpeg\tSandals
# 14\tChanel\t23,500\t35\tAs seen in picture\tIMG_9335.jpeg\tSandals
# 15\tFendi\t23,500\t32\tAs seen in picture\tIMG_9337.jpeg\tSandals
# 16\tGucci\t21,000\t29\tWhite, Black, Pink\tIMG_9338.jpeg\tSandals
# 17\tFashion school shoes\t18,800\t24,25,26,27,28,29,30\tBlack\tIMG_9280.jpeg\tShoes
# 18\tFashion shell(school shoes)\t18,500\t31\tAs seen in picture\tIMG_9285.jpeg\tShoes
# 19\tFashion school shoes\t18,500\t33\tAs seen in picture\tIMG_9287.jpeg\tShoes
# 20\tFashion sandals(with ribbon)\t15,000\t30\tPink\tIMG_9288.jpeg\tSandals
# 21\tFashion Gladiator sandals\t14,500\t36\tBlack\tIMG_9294.jpeg\tSandals
# 22\tKeaixdd Gladiator Sandals\t14,500\t36\tBlack\tIMG_9298.jpeg\tSandals
# 23\tDidawu Gladiator Sandals\t12,000\t31\tBlack\tIMG_9299.jpeg\tSandals
# 24\tFashion Gladiator Sandals\t13,000\t29\tAs seen in picture\tIMG_9300.jpeg\tSandals
# 25\tKUDING\t13,000\t28,31\tBlack\tIMG_9301.jpeg\tSandals
# 26\tFashion Sandals\t12,000\t28\tBlack\tIMG_9303.jpeg\tSandals
# 27\tFendi sandals\t25,800\t32\tAs seen in picture\tIMG_9306.jpeg\tSandals
# 28\tAdidas Sneakers\t25,000\t29,26,30\tAs seen in picture\tIMG_1263.jpeg\tShoes
# 29\tGucci White Sneakers\t25,000\t32\tAs seen in picture\tIMG_9214.jpeg\tShoes
# 30\tGucci Sneakers\t25,000\t27\tAs seen in picture\tIMG_9218.jpeg\tShoes
# 31\tFendi Roma Sneakers\t23,000\t34\tAs seen in picture\tIMG_9221.jpeg\tShoes
# 32\tDior Sneakers\t25,000\t29\tAs seen in picture\tIMG_9223.jpeg\tShoes
# 33\tBurberry Sneakers\t25,000\t33\tAs seen in picture\tIMG_9224.jpeg\tShoes
# 34\tDior Sneakers\t25,000\t27\tAs seen in pictures\tIMG_9225.jpeg\tShoes
# 35\tAdidas Sneakers\t21,000\t26,28\tAs seen in picture\tIMG_9228.jpeg\tShoes
# 36\tChanel flat shoe\t22,500\t36\tAs seen in picture\tIMG_9230.jpeg\tShoes
# 37\tChanel flat\t21,500\t30\tAs seen in picture\tIMG_9231.jpeg\tShoes
# 38\tDior flat\t22,500\t34\tAs seen in picture\tIMG_9232.jpeg\tShoes
# 39\tD&G White Sneakers\t25,000\t27\tAs seen in picture\tIMG_9237.jpeg\tShoes
# 40\tMoschino\t20,000\t34\tAs seen in picture\tIMG_9236.jpeg\tShoes
# 41\tBalenciaga Sneakers\t25,000\t30\tAs seen in picture\tIMG_9234.jpeg\tShoes
# 42\tGucci Tennis 1977\t25,000\t31\tAs seen in picture\tIMG_9233.jpeg\tShoes
# 43\tFendi\t25,000\t29\tAs seen in picture\tIMG_9235.jpeg\tShoes
# 44\tNike\t18,500\t29\tAs seen in picture\tIMG_9238.jpeg\tShoes
# 45\tFendi Sneakers\t21,500\t28\tAs seen in picture\tIMG_9240.jpeg\tShoes
# 46\tFendi\t26,000\t30\tAs seen in picture\tIMG_FENDI.jpeg\tShoes
# 47\tGivenchy Paris(Boot)\t27,000\t31\tAs seen in picture\tIMG_9209.jpeg\tShoes
# 48\tGucci Sneakers\t25,000\t33\tAs seen in picture\tIMG_9211.jpeg\tShoes
# 49\tLouis Vuitton\t25,000\t28\tAs seen in picture\tIMG_9213.jpeg\tShoes
# 50\tHZBB\t13,000\t26\tWhite\tIMG_9456.jpeg\tSandals
# 51\tFashion Kids\t10,500\t32\tWhite\tIMG_9458.jpeg\tSandals
# 52\tFashion\t15,500\t28\tCarton brown and white\tIMG_9459.jpeg\tSneakers
# 53\tLounge Slippers\t10,500\t27,28,29,30,31,32\tBlack, White, Sea Blue\tIMG_9461.jpeg\tSlippers
# 54\tNike rubber shoe\t9,500\t23,24,25,26,27,28,29,30,31,32,33\tWhite, Pink\tIMG_9462.jpeg\tShoes
# 55\tContinental\t20,000\t25,26,27,28,29,30,31,32,33,34,35\tGreen\tIMG_9463.jpeg\tSneakers
# 56\tAdidas bounce\t20,000\t28,29,30,31,32,33,34,35\tWhite and Black\tIMG_9464.jpeg\tSneakers
# 57\tYeezy Ortholite\t18,000\t31\tWhite\tIMG_9465.jpeg\tSneakers
# 58\tFashion Sport\t20,000\t32\tWhite\tIMG_9466.jpeg\tSneakers
# 59\tFashion Sport\t20,000\t27\tPurple\tIMG_9469.jpeg\tAll-Stars
# 60\tDream Pairs\t15,500\t26,28,34\tGray\tIMG_9470.jpeg\tSneakers
# 61\tChampion\t14,000\t22\tPink, Black\tIMG_9471.jpeg\tSneakers
# 62\tAdidas\t15,000\t26,27,28,29,30\tBlack/white and white\tIMG_9472.jpeg\tSneakers
# 63\tFendi Roma\t23,000\t29\tBlack\tIMG_9473.jpeg\tSneakers
# 64\tDolce&Gabbana\t23,000\t28\tBlack\tIMG_9474.jpeg\tSneakers
# 65\tFendi\t23,000\t30\tBlack\tIMG_9476.jpeg\tSneakers
# 66\tChanel\t18,500\t34\tWhite\tIMG_9477.jpeg\tSneakers
# 67\tLouis Vuitton\t20,000\t35\tBlack\tIMG_9478.jpeg\tSneakers
# 68\tSTAY\t10,500\t27\tWhite\tIMG_9479.jpeg\tSneakers
# 69\tDolce&Gabbana\t23,000\t28,29\tBlack\tIMG_9480.jpeg\tSneakers
# 70\tFendi\t23,000\t35\tWhite\tIMG_9481.jpeg\tSneakers
# 71\tFendi\t23,000\t30\tBlack\tIMG_9482.jpeg\tSneakers
# 72\tGucci\t23,000\t29\tBlack\tIMG_9483.jpeg\tSneakers
# 73\tDolce&Gabbana\t23,000\t27\tBlack\tIMG_9484.jpeg\tSneakers
# 74\tGucci\t23,000\t25\tWhite\tIMG_9485.jpeg\tSneakers
# 75\tChristian Dior\t23,000\t33\tBlack\tIMG_9491.jpeg\tSneakers
# 76\tDolce&Gabbana\t23,000\t27\tWhite\tIMG_9490.jpeg\tSneakers
# 77\tGucci sneakers\t23,000\t32\tBlack\tIMG_9488.jpeg\tSneakers
# 78\tGucci sneakers\t23,000\t32\tBlack\tIMG_9487.jpeg\tSneakers
# 79\tFILA\t25,000\t30,32\tBlack\tIMG_9486.jpeg\tSneakers
# 80\tMeng Ke Xuan\t13,000\t30\tBlack\tIMG_9578.jpeg\tParty Sandals
# 81\tFashion Shoes\t14,500\t36\tBlack\tIMG_9575.jpeg\tSandals
# 82\tDida Wu\t10,500\t27\tSilver\tIMG_9574.jpeg\tShoes
# 83\tFashion\t15,000\t30\tPink\tIMG_9572.jpeg\tSandals
# 84\tMeng Ke Xuan\t13,000\t25\tBlack, Pink, Silver white\tIMG_9571.jpeg\tParty Sandals
# 85\tKUDING\t15,500\t26\tBlack and Red\tIMG_9567.jpeg\tSandals
# 86\tPrincess green\t13,000\t35,36\tPurple\tIMG_9559.jpeg\tSandals
# 87\tGD Sneakers\t12,500\t31\tBlack\tIMG_9560.jpeg\tShoes
# 88\tBurberry\t18,500\t30\tBlack\tIMG_9562.jpeg\tBoot
# 89\tFashion\t12,000\t30\tGreen\tIMG_9564.jpeg\tSneakers
# 90\tXIAOSAGOU\t21,000\t32\tNude\tIMG_9557.jpeg\tBoot
# 91\tFashion\t15,000\t27\tPink\tIMG_9565.jpeg\tSandals
# 92\tSunitu\t18,500\t27\tBlack\tIMG_9558.jpeg\tSandals
# 93\tFashion\t15,000\t28, 32\tGreen and white\tIMG_9561.jpeg\tSlippers
# 94\tFashion\t12,000\t28\tWhite\tIMG_9585.jpeg\tShoes
# 95\tJINYANGYANG\t10,500\t29\tBlack\tIMG_9584.jpeg\tSandals
# 96\tSupreme\t15,500\t27,28,29,30,31,32\tBlack\tIMG_9589.jpeg\tSneakers
# 97\tDream Paris\t10,500\t28,29,30,31,32,33,34,35,36,37,38\tBlack and Red\tIMG_9592.jpeg\tShoes
# 98\tDeerway\t13,500\t32\tBlue\tIMG_9588.jpeg\tSandals
# 99\tJABIOR\t12,500\t24,30\tBlack and White\tIMG_9582.jpeg\tShoes
# 100\tFashion\t12,500\t27\tWhite\tIMG_9586.jpeg\tShoes
# 101\tFashion\t17,500\t31\tRed\tIMG_9581.jpeg\tShoes
# 102\tButterfly\t10,500\t25\tBrown and white\tIMG_9580.jpeg\tSandals
# 103\tFashion\t10,000\t29\tBlack\tIMG_9577.jpeg\tSandals
# 104\tSports\t13,500\t30\tBlack\tIMG_9576.jpeg\tSandals
# 105\tOff-White(Sport)\t13,500\t29\tBlack\tIMG_9568.jpeg\tSandals
# 106\tBOBDOG\t13,500\t28\tBlue\tIMG_9566.jpeg\tSandals
# 107\tFashion\t13,500\t29\tWhite\tIMG_9573.jpeg\tSandals
# """

# # ----------------------------
# # Helper parsing functions
# # ----------------------------
# def parse_price_to_int(price_str):
#     # remove non-digits and convert to int; empty -> 0
#     if not price_str:
#         return 0
#     digits = re.sub(r"[^\d]", "", price_str)
#     return int(digits) if digits else 0
#
# def split_sizes(sizes_str):
#     if not sizes_str:
#         return []
#     # replace spaces and split on commas
#     s = sizes_str.replace(" ", "")
#     parts = [p for p in s.split(",") if p]
#     return parts
#
# def split_colors(colors_str):
#     if not colors_str:
#         return []
#     # split on commas, also on " and " or "&" or "/"
#     # normalize
#     s = colors_str.replace(" & ", ",").replace("&", ",").replace("/", ",")
#     parts = [p.strip() for p in re.split(r",", s) if p.strip()]
#     return parts
#
# # ----------------------------
# # Parse RAW_DATA into records
# # ----------------------------
# lines = [l.strip() for l in RAW_DATA.strip().splitlines() if l.strip()]
# header = lines[0].split("\t")
# rows = []
# for line in lines[1:]:
#     cols = line.split("\t")
#     # ensure we have 7 columns (pad if some rows miss category)
#     while len(cols) < len(header):
#         cols.append("")
#     row = dict(zip(header, cols))
#     rows.append(row)
#
# # ----------------------------
# # Create engine, session, tables
# # ----------------------------
# engine = create_engine(DB_URL, echo=False, future=True)
# Base.metadata.drop_all(engine)
# Base.metadata.create_all(engine)
# Session = sessionmaker(bind=engine, future=True)
# session = Session()
#
# # ----------------------------
# # Insert data
# # ----------------------------
# items_cache = {}  # name -> Item
#
# for r in rows:
#     name = r.get("Name", "").strip()
#     if not name:
#         continue
#     price_raw = r.get("Price", "").strip()
#     price_int = parse_price_to_int(price_raw)
#     sizes_raw = r.get("Size", "").strip()
#     colors_raw = r.get("Colour", "").strip()
#     img_url = r.get("img_url", "").strip()
#     category = r.get("Category", "").strip()
#
#     # Create or reuse Item by name + img + category (avoid duplicates)
#     key = (name, img_url, category)
#     if key in items_cache:
#         item_obj = items_cache[key]
#     else:
#         item_obj = Item(name=name, img_url=img_url, category=category)
#         session.add(item_obj)
#         session.flush()  # get item_obj.id
#         items_cache[key] = item_obj
#
#     # parse sizes and colors
#     sizes = split_sizes(sizes_raw)
#     colors = split_colors(colors_raw)
#
#     # If sizes and colors are both lists, produce all combos.
#     # If only sizes present, create variant per size with color preserved.
#     # If sizes empty but colors present, create variants for colors (size empty).
#     if sizes and colors:
#         for s in sizes:
#             for c in colors:
#                 v = Variants(color=c.strip(), size=s.strip(), price=price_int, item_id=item_obj.id)
#                 session.add(v)
#     elif sizes and not colors:
#         for s in sizes:
#             v = Variants(color=None, size=s.strip(), price=price_int, item_id=item_obj.id)
#             session.add(v)
#     elif colors and not sizes:
#         for c in colors:
#             v = Variants(color=c.strip(), size=None, price=price_int, item_id=item_obj.id)
#             session.add(v)
#     else:
#         # no sizes/colors specified -> single variant with no size/color
#         v = Variants(color=None, size=None, price=price_int, item_id=item_obj.id)
#         session.add(v)
#
# # commit all
# session.commit()
#
# print(f"Database '{DB_FILENAME}' created and populated with {len(items_cache)} items.")
# session.close()

#!/usr/bin/env python3
"""
seed_shop_db.py

Creates shop.db with updated schema:
- Item
- Variants
- User
- UserCart  (with quantity + variant_id)

Populates ONLY Item + Variants from the provided data table.
"""

from sqlalchemy import (
    Integer, String, ForeignKey, create_engine
)
from sqlalchemy.orm import registry, relationship, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import re

# ----------------------------
# CONFIG
# ----------------------------
DB_FILENAME = "shop.db"
DB_URL = f"sqlite:///{DB_FILENAME}"

Base = declarative_base()

# ----------------------------
# MODELS
# ----------------------------

class Item(Base):
    __tablename__ = "item"
    id = Integer.__call__(primary_key=True)
    id = Integer
    id = None

class Item(Base):
    __tablename__ = "item"
    id = Integer.__call__(primary_key=True)


class Item(Base):
    __tablename__ = "item"
    id = Integer.__call__(primary_key=True)


# ---- FIXED VERSION ----
class Item(Base):
    __tablename__ = "item"
    id = Column(Integer, primary_key=True)
    name = Column(String(1000), nullable=False)
    img_url = Column(String(250))
    category = Column(String(1000))

class Variants(Base):
    __tablename__ = "variants"
    id = Column(Integer, primary_key=True)
    color = Column(String(100))
    size = Column(String(100))
    price = Column(Integer)
    item_id = Column(Integer, ForeignKey("item.id"))

class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True)
    password = Column(String(100))
    name = Column(String(1000))

class UserCart(Base):
    __tablename__ = "user_cart"
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("user.id"))
    item_id = Column(Integer, ForeignKey("item.id"))
    variant_id = Column(Integer, ForeignKey("variants.id"))
    quantity = Column(Integer, default=1)

# ----------------------------
# RELATIONSHIPS (imperative mapping)
# ----------------------------
mapper_registry = registry()

mapper_registry.map_imperatively(
    Item, Item.__table__,
    properties={
        "variants": relationship(Variants, backref="items", cascade="all, delete-orphan"),
        "user_cart": relationship(UserCart, backref="user_item")
    }
)

mapper_registry.map_imperatively(
    Variants, Variants.__table__,
    properties={
        "user_cart": relationship(UserCart, backref="variant")
    }
)

mapper_registry.map_imperatively(
    User, User.__table__,
    properties={
        "user_cart": relationship(UserCart, backref="customer")
    }
)

mapper_registry.map_imperatively(
    UserCart, UserCart.__table__
)

# ----------------------------
# RAW DATA
# ----------------------------
RAW_DATA = """(same very long RAW_DATA you pasted earlier)"""

# ----------------------------
# Helpers
# ----------------------------
def parse_price_to_int(price_str):
    if not price_str:
        return 0
    digits = re.sub(r"[^\d]", "", price_str)
    return int(digits) if digits else 0

def split_sizes(sizes_str):
    if not sizes_str:
        return []
    s = sizes_str.replace(" ", "")
    return [p for p in s.split(",") if p]

def split_colors(colors_str):
    if not colors_str:
        return []
    s = colors_str.replace(" & ", ",").replace("&", ",").replace("/", ",")
    return [p.strip() for p in s.split(",") if p.strip()]

# ----------------------------
# Parse table
# ----------------------------
lines = [l.strip() for l in RAW_DATA.strip().splitlines() if l.strip()]
headers = lines[0].split("\t")
rows = []

for line in lines[1:]:
    cols = line.split("\t")
    while len(cols) < len(headers):
        cols.append("")
    rows.append(dict(zip(headers, cols)))

# ----------------------------
# Create DB + Insert
# ----------------------------
engine = create_engine(DB_URL, echo=False, future=True)
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine, future=True)
session = Session()

items_cache = {}

for r in rows:
    name = r.get("Name", "").strip()
    if not name:
        continue

    price_int = parse_price_to_int(r.get("Price", "").strip())
    sizes = split_sizes(r.get("Size", "").strip())
    colors = split_colors(r.get("Colour", "").strip())

    img = r.get("img_url", "").strip()
    cat = r.get("Category", "").strip()

    key = (name, img, cat)

    if key not in items_cache:
        item = Item(name=name, img_url=img, category=cat)
        session.add(item)
        session.flush()
        items_cache[key] = item
    else:
        item = items_cache[key]

    # create variants
    if sizes and colors:
        for s in sizes:
            for c in colors:
                session.add(Variants(size=s, color=c, price=price_int, item_id=item.id))

    elif sizes:
        for s in sizes:
            session.add(Variants(size=s, color=None, price=price_int, item_id=item.id))

    elif colors:
        for c in colors:
            session.add(Variants(size=None, color=c, price=price_int, item_id=item.id))

    else:
        session.add(Variants(size=None, color=None, price=price_int, item_id=item.id))

session.commit()
session.close()

print(f"Created shop.db with {len(items_cache)} items and all variants.")

