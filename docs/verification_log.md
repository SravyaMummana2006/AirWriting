# AirWriting Verification Log

## Unit Tests (`tests/test_fingers_up.py`)

Command run on `2026-11-26`:
```powershell
cd "C:\Users\Sravya mummana\AirWriting"
py -3.11 -m pytest -v
```

Output:
```text
============================= test session starts =============================
platform win32 -- Python 3.11.9, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\Sravya mummana\AppData\Local\Programs\Python\Python311\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\Sravya mummana\AirWriting
plugins: anyio-4.12.1
collecting ... collected 3 items

tests/test_fingers_up.py::test_fingers_up_right_hand_thumb_and_index PASSED [ 33%]
tests/test_fingers_up.py::test_fingers_up_left_hand_thumb_and_index PASSED [ 66%]
tests/test_fingers_up.py::test_get_smooth_line_linear_interpolation PASSED [100%]

======================== 3 passed, 2 warnings in 9.06s ========================
```

## Notes
- Live webcam loop (`main()`) was not executed in this headless session (requires a physical webcam and OpenCV GUI window).
