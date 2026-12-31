namespace AviUtl2FAT.Core;

public sealed record ControlCommand(string Id, string Text);

public sealed record ControlAction(
    string Id,
    string Name,
    IReadOnlyDictionary<string, string>? Parameters = null);

public sealed record ControlActionResult(
    string ActionId,
    bool Succeeded,
    string? Message = null,
    Exception? Error = null);

public interface IControlCommandParser
{
    Task<IReadOnlyList<ControlAction>> ParseAsync(ControlCommand command, CancellationToken cancellationToken);
}

public interface IControlActionExecutor
{
    Task<ControlActionResult> ExecuteAsync(ControlAction action, CancellationToken cancellationToken);
}

/// <summary>Optional V2.1 extension point. Implementations must be created lazily.</summary>
public interface IControlAiConnector
{
    Task<IReadOnlyList<ControlAction>> CreateActionsAsync(ControlCommand command, CancellationToken cancellationToken);
}

public interface IControlModeService
{
    Task<IReadOnlyList<ControlActionResult>> ExecuteAsync(ControlCommand command, CancellationToken cancellationToken);
}

/// <summary>
/// Lightweight V2.1 Control Mode foundation. Constructing this service performs
/// no model loading, process startup, file scan, or network access.
/// </summary>
public sealed class ControlModeService(
    IControlCommandParser parser,
    IControlActionExecutor executor) : IControlModeService
{
    public async Task<IReadOnlyList<ControlActionResult>> ExecuteAsync(
        ControlCommand command,
        CancellationToken cancellationToken)
    {
        ArgumentNullException.ThrowIfNull(command);
        cancellationToken.ThrowIfCancellationRequested();

        var actions = await parser.ParseAsync(command, cancellationToken).ConfigureAwait(false);
        var results = new List<ControlActionResult>(actions.Count);
        foreach (var action in actions)
        {
            cancellationToken.ThrowIfCancellationRequested();
            try
            {
                results.Add(await executor.ExecuteAsync(action, cancellationToken).ConfigureAwait(false));
            }
            catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
            {
                throw;
            }
            catch (Exception error)
            {
                results.Add(new(action.Id, false, error.Message, error));
            }
        }
        return results;
    }
}
