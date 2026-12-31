using AviUtl2FAT.Core;
using Xunit;

namespace AviUtl2FAT.Core.Tests;

public sealed class ControlModeTests
{
    [Fact]
    public async Task ExecutesParsedActionsInOrder()
    {
        var executed = new List<string>();
        var parser = new StubParser([new("1", "first"), new("2", "second")]);
        var service = new ControlModeService(parser, new StubExecutor(executed));

        var results = await service.ExecuteAsync(new("command", "test"), CancellationToken.None);

        Assert.Equal(["1", "2"], executed);
        Assert.All(results, result => Assert.True(result.Succeeded));
    }

    [Fact]
    public async Task IsolatesActionFailureAndContinues()
    {
        var parser = new StubParser([new("bad", "fail"), new("good", "continue")]);
        var service = new ControlModeService(parser, new FailingExecutor());

        var results = await service.ExecuteAsync(new("command", "test"), CancellationToken.None);

        Assert.False(results[0].Succeeded);
        Assert.True(results[1].Succeeded);
    }

    [Fact]
    public async Task CancellationStopsBeforeExecution()
    {
        using var cancellation = new CancellationTokenSource();
        cancellation.Cancel();
        var service = new ControlModeService(new StubParser([]), new StubExecutor([]));

        await Assert.ThrowsAnyAsync<OperationCanceledException>(() =>
            service.ExecuteAsync(new("command", "test"), cancellation.Token));
    }

    private sealed class StubParser(IReadOnlyList<ControlAction> actions) : IControlCommandParser
    {
        public Task<IReadOnlyList<ControlAction>> ParseAsync(ControlCommand command, CancellationToken cancellationToken) =>
            Task.FromResult(actions);
    }

    private sealed class StubExecutor(List<string> executed) : IControlActionExecutor
    {
        public Task<ControlActionResult> ExecuteAsync(ControlAction action, CancellationToken cancellationToken)
        {
            executed.Add(action.Id);
            return Task.FromResult(new ControlActionResult(action.Id, true));
        }
    }

    private sealed class FailingExecutor : IControlActionExecutor
    {
        public Task<ControlActionResult> ExecuteAsync(ControlAction action, CancellationToken cancellationToken) =>
            action.Id == "bad"
                ? throw new InvalidOperationException("expected")
                : Task.FromResult(new ControlActionResult(action.Id, true));
    }
}
