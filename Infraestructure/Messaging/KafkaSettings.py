class KafkaSettings:
    def __init__(
        self,
        bootstrap_servers: str = "",
        log_topic: str = "",
        consumer_group: str = "",
        message_timeout_ms: int = 5000,
        request_timeout_ms: int = 3000,
        auto_offset_reset: str = "earliest",
        enable_auto_commit: bool = False
    ):
        self.bootstrap_servers = bootstrap_servers
        self.log_topic = log_topic
        self.consumer_group = consumer_group
        self.message_timeout_ms = message_timeout_ms
        self.request_timeout_ms = request_timeout_ms
        self.auto_offset_reset = auto_offset_reset
        self.enable_auto_commit = enable_auto_commit