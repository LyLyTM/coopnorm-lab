# coopnorm-lab

Chuẩn mực xã hội trong trò chơi hợp tác, census exact: khi nào chuẩn
mực **thu hẹp**, **mở rộng**, hay **dịch chuyển hẳn** tập phân bổ ổn
định so với core?

## Nguồn cảm hứng và giới hạn

Paper: James Branca, Bryce Morsky, *A cooperative game-theoretic
model of social norms* (arXiv:2612.38165, nộp 23/12/2026,
https://arxiv.org/abs/2612.38165). Chỉ đọc abstract. Theo abstract:
chuẩn mực là niềm tin của cá nhân về phân bổ chấp nhận được cho
người chơi trong một liên minh; bao quát chuẩn mực quy định, phổ
quát, theo vai trò và đạo đức; mô hình hoá được sự xói mòn chuẩn mực
qua quan sát quá trình hình thành liên minh; chuẩn mực có thể thu
hẹp, mở rộng hoặc dẫn tới tập phân bổ ổn định hoàn toàn khác tuỳ
niềm tin và trò chơi.

Lab này **không tái lập** mô hình của paper. Nó tự hình thức hoá một
phiên bản rời rạc exact và census độc lập:

- Trò chơi hợp tác `n` người, hàm đặc trưng `v(S)` nguyên, tổng
  `v(N) = T`. Phân bổ là lưới nguyên (bước `1/T` của tổng).
- Chuẩn mực là vị từ trên phân bổ trong một liên minh, viết theo
  **tỉ phần** của tổng liên minh (không phụ thuộc thang): bằng nhau
  trong dung sai `delta`, trần tỉ phần `cap`, sàn tỉ phần `floor`,
  tỉ lệ `max <= r*min`, trần theo vai trò, dải quy định. Liên minh
  một người được miễn (không có gì để chia), giữ tính hợp lý cá nhân.
- Ba tập ổn định so với core: **block-stable** (không liên minh nào
  có lệch chặn yếu *chấp nhận được theo chuẩn mực* — chuẩn mực chỉ
  răn đe lệch, nên tập này luôn chứa core: mở rộng), **norm-stable**
  (block-stable và phân bổ cuối tự nó chấp nhận được — có thể thu
  hẹp hoặc rời hẳn core), **core-and-norm** (thu hẹp thuần).
- Niềm tin dị thể: mỗi người một chuẩn mực riêng; lệch chấp nhận
  được theo quy tắc gộp trên thành viên lệch (nhất trí / đa số /
  bất kỳ ai); phân bổ cuối phải được mọi người chấp nhận.
- Xói mòn: quan sát liên minh hình thành với phân bổ vi phạm chuẩn
  mực thì dung sai nới một bước.

Mọi số đều exact (số nguyên/`Fraction`), không Monte Carlo. Lưới
phân bổ có artefact chẵn-lẻ ở `T` nhỏ — xem phát hiện cuối.

## Phát hiện chính (benchmark 10 bảng, ~14 giây)

- **Ba chế độ của abstract đều xuất hiện, và cơ chế quyết định là
  chuẩn mực "cắn" mạnh ở kích thước liên minh nào.** Census 125 trò
  chơi 3 người (giá trị cặp ∈ {0,6,12,18,24}, `T=24`, 325 phân bổ;
  20 trò core rỗng): trần `cap=1/2` mở rộng core ở 123/125 trò, cứu
  19/20 trò core rỗng, và norm-stable **rời hẳn core** ở 22 trò.
  Chuẩn mực bằng nhau tuyệt đối `eq0` cũng cứu 19/20 nhưng **không
  bao giờ** rời core (0/125) — nó cắn mạnh nhất ở liên minh toàn
  thể nên phân bổ cuối chấp nhận được chỉ là chia đều, vốn nằm
  trong core mỗi khi ổn định. Trần `cap=1/2` cắn cặp thành chia
  đều tuyệt đối nhưng ở liên minh toàn thể chỉ cấm ai vượt nửa
  tổng, nên tập ổn định dịch chuyển được. Trần theo vai trò
  (3/4, 1/2, 1/2) rời core 18/125.
- **Sàn không bao giờ cứu core rỗng; trần/bằng nhau cứu gần hết.**
  `floor=1/6` cứu 0/20 trò core rỗng (sàn trong lệch cặp yếu: lệch
  bất bình đẳng vẫn qua sàn), trong khi `cap=1/2` và `eq0` cứu
  19/20. Trò duy nhất không chuẩn mực nào cứu được là majority
  thuần (mọi cặp lấy tất cả): lệch chia đều của cặp vẫn chặn mọi
  phân bổ. Tỉ lệ `ratio2` cứu 9/20, ở giữa.
- **Thu hẹp có thể giết sạch ổn định.** Trò apex (core duy nhất
  `(24,0,0)`): mọi chuẩn mực xét đều cho norm-stable rỗng — điểm
  core vi phạm chuẩn mực, còn mọi phân bổ chấp nhận được đều bị
  chặn bởi lệch chấp nhận được. Census: `eq0` làm norm-stable rỗng
  dù core không rỗng ở 78/105 trò; `cap=1/2` chỉ 3/105.
- **Vách `cap = 1/2`.** Trần dưới 1/2: không phân bổ cặp nào chấp
  nhận được (hai người mỗi người < nửa tổng không cộng đủ tổng),
  nên không cặp nào chặn được nữa — block-stable = toàn bộ 325
  phân bổ ở mọi trò, kể cả majority. Đúng tại `cap=1/2` sụp xuống
  (pairbonus 325 → 45, majority 325 → 0). Chuẩn mực "quá nghiêm"
  không thu hẹp ổn định mà vô hiệu hoá mọi đe doạ lệch.
- **Xói mòn: block-stable co đơn điệu, norm-stable phi đơn điệu.**
  Nới trần 1/3 → 1: block-stable giảm đơn điệu về core ở mọi trò
  (định lý của mô hình, test kiểm chứng). Nhưng norm-stable của trò
  asym đi 1 → 28 → 47 → **59** → 33 → 15: đỉnh ở trần trung gian
  7/12, lớn gấp ~4 lần core (15). Chuẩn mực xói mòn một phần cho
  tập ổn định-chấp-nhận-được lớn nhất — nghiêm quá thì phân bổ cuối
  không qua, lỏng quá thì lệch chặn quay lại. Quan sát lặp lại lệch
  (9,3) nới trần 1/2 → 3/4 rồi dừng đúng tại tỉ phần đã quan sát:
  xói mòn tự giới hạn ở mức vi phạm đã thấy.
- **Niềm tin dị thể: hai người nghiêm là đủ, một người lỏng phá
  hết nếu quy tắc là "bất kỳ ai".** Pairbonus, mỗi người trần ∈
  {1/2, 2/3, 1}, nhất trí: profile có ≥2 người trần 1/2 cho cứu
  tối đa (block-stable 45), 0 người nghiêm thì không cứu được gì.
  Quy tắc đa số trùng nhất trí cho cặp (đa số nghiêm ngặt của 2 là
  cả hai) nên hai quy tắc cho kết quả giống hệt ở mọi trò 3 người;
  quy tắc "bất kỳ ai" (một thành viên thấy chấp nhận được là lệch
  được phép) sụp pairbonus 45 → 0.
- **Bất bình đẳng: mở rộng làm bẩn, norm-stable làm sạch hơn core.**
  Trần 1/2: Gini trung bình của block-stable cao hơn core ở mọi trò
  (asym 0,304 so 0,246) vì chuẩn mực bảo vệ cả phân bổ lệch; nhưng
  norm-stable sạch hơn core (asym 0,229; glove 0,186 so core 0,293)
  và giữ nguyên phân bổ có người thiệt nhất tốt nhất. Apex:
  block-stable chứa phân bổ có min = 5 (core min = 0) — chuẩn mực
  bảo vệ được phân bổ công bằng hơn nhiều so với điểm core duy nhất,
  dù không phân bổ nào trong đó tự nó qua chuẩn mực.
- **Bốn người: chuẩn mực cứu majority nhưng không cứu được tính
  chấp nhận.** Majority 4 người (bất kỳ 3 người lấy tất cả, core
  rỗng): `eq0` cho block-stable 504/2925 nhưng norm-stable rỗng
  (chia đều bị bộ ba chia đều chặn); `cap=1/2` không cứu được gì
  (bộ ba lệch trần 1/2 vẫn chặn); `cap=1/3` ép lệch bộ ba thành chia đều tuyệt đối
  (block-stable 504 như `eq0`; dưới 1/3 mới vô hiệu hoá hẳn). Pairbonus 4 người core là điểm chia đều
  duy nhất; `cap=1/3` mở block-stable lên 1557.
- **Artefact lưới là thật và lớn.** Pairbonus `T=12` (giá trị cặp 9
  lẻ, chia đều 4,5 ngoài lưới): block-stable = 91/91, kết luận sai
  "chuẩn mực cứu mọi phân bổ". `T=24`: 45/325 = 9/65; `T=48`:
  198/1225. Mọi census trong lab dùng `T` chẵn với giá trị cặp chẵn
  để lệch chia đều nằm trên lưới; kích thước tập ổn định của pairbonus hội tụ
  theo lưới thay vì nhảy artefact.

## Chạy

```bash
python3 -m unittest discover -s tests   # 21 test
python3 benchmarks/bench.py             # 10 bảng, ~14 giây
```

Thư viện chuẩn thuần, Python 3.10+.

## Hướng tiếp (v0.2)

Đọc toàn văn mô hình gốc đối chiếu định nghĩa niềm tin/chuẩn mực;
phân bổ hữu tỉ liên tục thay lưới (feasibility exact theo từng loại
chuẩn mực); chuẩn mực trên phân bổ của liên minh *không* hình thành;
xói mòn hai chiều (quan sát tuân thủ làm chuẩn mực nghiêm lại) và
điểm cố định niềm tin; n=5 census chọn lọc; least-core epsilon dưới
chuẩn mực; so Shapley/nucleolus với norm-stable.

---

*English summary: exact census of social norms in cooperative games,
inspired by arXiv:2612.38165 (abstract only). Norms are share-based
predicates on coalition allocations; three stable sets (block-stable,
norm-stable, core-and-norm) are compared with the core over named
games, a 125-game census, heterogeneous beliefs, erosion dynamics,
and 4-player games. Caps rescue empty cores and can shift the stable
set disjoint from the core (22/125 games); equality norms rescue but
never shift; floors never rescue; a cap below 1/2 disables all pair
deviations; erosion shrinks block-stability monotonically but
norm-stability peaks at intermediate strictness.*
