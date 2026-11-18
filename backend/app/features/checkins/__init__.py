"""Daily Check-in: xác nhận kế hoạch hằng ngày trước hạn (docs/spec.md §3.5).

`daily_checkins` chỉ chứa bản ghi đã xác nhận (on_time/late); `not_checked_in` và `exempt` là trạng thái SUY RA khi truy vấn
(quyết định v1.1). Không import `router` ở đây để tránh import vòng.
"""
