# ============================================================
#  Application services (write side) for training.
#
#  Orchestrates use cases: validates input through serializers,
#  applies business rules, and persists changes via the ORM.
#  Views call services; services never know about HTTP.
#
#  [FUTURE] Implement use-case functions here, e.g.:
#      def create_something(*, name: str) -> Model: ...
# ============================================================