%% A tiny counter process.
-module(counter).
-export([start/1, bump/1, value/1]).

-define(TIMEOUT, 5000).

-record(state, {count = 0, name}).

-type reply() :: {ok, integer()}.

start(Name) ->
    spawn(fun() -> loop(#state{name = Name}) end).

bump(Pid) ->
    Pid ! bump,
    ok.

-spec value(pid()) -> reply() | timeout.
value(Pid) ->
    Pid ! {value, self()},
    receive
        {ok, N} -> {ok, N}
    after ?TIMEOUT -> timeout
    end.

loop(State = #state{count = N}) ->
    receive
        bump ->
            loop(State#state{count = N + 1});
        {value, From} ->
            From ! {ok, N},
            loop(State)
    end.
