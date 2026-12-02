修改 `maintenance_due(now, last, interval)`。`now` 与 `last` 是同一个 uint32 毫秒计数器读数；两次观察之间的实际间隔小于一整轮回绕，提醒周期不超过 `INT32_MAX`。已过去的毫秒数大于等于周期时返回真，否则假。零周期立即到期。保留签名，不读取系统时间。

Correct the elapsed-time comparison for a wrapping 32-bit millisecond counter. The elapsed gap is less than a full wrap and the interval at most INT32_MAX; include the exact boundary, including interval zero. Preserve the C interface.
