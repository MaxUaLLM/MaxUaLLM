<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg" />
  <img src="assets/header-light.svg" width="100%" alt="Ma0x: someone should really fix this / fixed it and sent the patch upstream" />
</picture>

### merged upstream

**biggest projects**

<!--POPULAR_PRS:start-->
- [`ReactiveX/RxJava#8530`](https://github.com/ReactiveX/RxJava/pull/8530) 4.x: Add Streamable doOnTerminate operator (48.1k ★)
- [`renovatebot/renovate#48731`](https://github.com/renovatebot/renovate/pull/48731) fix(manager/gradle): resolve interpolated plugin ID in id "..." version "..." form (23.6k ★)
- [`grpc-ecosystem/grpc-gateway#7871`](https://github.com/grpc-ecosystem/grpc-gateway/pull/7871) fix(openapiv3): share one path item between templates that differ only in parameter names (20.0k ★)
<!--POPULAR_PRS:end-->

**most interesting**

<!--FEATURED_PRS:start-->
- [`ReactiveX/RxJava#8498`](https://github.com/ReactiveX/RxJava/pull/8498) Add Streamable doFinally operator<br><sub>a cleanup hook for RxJava 4's async pull streams that runs once, whether the stream completes, fails or is stopped early</sub>
- [`repowise-dev/repowise#7135`](https://github.com/repowise-dev/repowise/pull/7135) link a hyphenated Cargo crate from its underscored import name<br><sub>`use async_trait` now resolves to the `async-trait` crate, and a PyPI package with the same import name still wins</sub>
- [`open-telemetry/otel-arrow#5048`](https://github.com/open-telemetry/otel-arrow/pull/5048) use safe slicing in protobuf reader read_bytes<br><sub>replaced an `unsafe` unchecked slice in a Rust protobuf reader with a checked split, same behavior on truncated input</sub>
<!--FEATURED_PRS:end-->

**latest**

<!--RECENT_PRS:start-->
- [`open-telemetry/otel-arrow#5119`](https://github.com/open-telemetry/otel-arrow/pull/5119) fix(engine): install mimalloc on every platform and report the active allocator
- [`emqx/emqx#20472`](https://github.com/emqx/emqx/pull/20472) fix(tls): make server_name_indication = disable turn SNI off
- [`johnkerl/miller#2393`](https://github.com/johnkerl/miller/pull/2393) Return an error from strpntime and gmt2nsec outside the int64 nanosecond range
<!--RECENT_PRS:end-->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/upstream-dark.svg" />
  <img src="assets/upstream-light.svg" width="100%" alt="git diff --stat of the repositories my pull requests were merged into" />
</picture>
