# Foundry Local Basics

Foundry Local is an on-device AI runtime from Microsoft. It runs large language models
directly on a user's machine, with no cloud account, no Azure subscription and no
internet connection required at inference time.

## Installation

On Windows, install the CLI with winget: `winget install Microsoft.FoundryLocal`.
On macOS use Homebrew. After installing, close and reopen the terminal so that the
`foundry` command is available on PATH. Verify with `foundry --version`.

## Service and models

The local inference service listens on port 5272 by default and exposes an
OpenAI-compatible REST API. Use `foundry model list` to see available model aliases,
`foundry model download <alias>` to cache a model, and `foundry service start` to start
the service manually.

## Hardware acceleration

Foundry Local automatically selects the best model variant for the hardware it finds.
If an NVIDIA CUDA GPU is present it downloads the CUDA-optimised variant. With a
Qualcomm NPU it uses the NPU variant. On machines with neither, it falls back to the
CPU-optimised variant, which is slower but works everywhere.

## Python SDK

Install `foundry-local-sdk-winml` on Windows for hardware acceleration, or
`foundry-local-sdk` on macOS and Linux. Do not install both packages in the same
environment, because they have conflicting onnxruntime dependencies.