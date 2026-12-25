"""第4.2、4.3節的案例，以及第3節各範例的輸出。"""
from mahjong_shanten import analyze, lookahead

print("=== 3.4 的範例（場上見到一張二筒）===")
analyze("1239m34456p789s55z", "2p", top=2)

print("\n=== 案例一：已見牌改變最佳打法 ===")
analyze("12367m3444p12235s", top=3)
analyze("12367m3444p12235s", "55s", top=3)

print("\n=== 案例二：模型看不到的差別 ===")
analyze("335m22356p345567s", top=3)
lookahead("335m22356p345567s", "5m")
lookahead("335m22356p345567s", "3p")
