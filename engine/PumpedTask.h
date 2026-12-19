#pragma once

#include <chrono>
#include <functional>
#include <future>
#include <utility>

namespace OpenYAMM::Engine
{
// Waits for a future on the calling thread and calls pump meanwhile, so a loading screen keeps moving.
template<typename Future>
void waitPumped(const std::function<void()> &pump, const Future &future)
{
    while (pump && future.wait_for(std::chrono::milliseconds(4)) != std::future_status::ready)
    {
        pump();
    }
}

// Runs the task on a worker thread while the calling thread calls pump, and returns its result or rethrows its
// exception. Without a pump the task runs on the calling thread. The task must not call bgfx or touch what the pump
// uses; the caller's own state is safe, as the caller waits here.
template<typename Task>
auto runPumped(const std::function<void()> &pump, Task &&task) -> decltype(task())
{
    if (!pump)
    {
        return task();
    }

    std::future<decltype(task())> future = std::async(std::launch::async, std::forward<Task>(task));
    waitPumped(pump, future);
    return future.get();
}
}
