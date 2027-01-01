module Counter exposing (Model, main)

import Browser
import Html exposing (button, div, text)
import Html.Events exposing (onClick)


-- How far the count may go.
limit : Int
limit =
    10


type Msg
    = Increment
    | Reset


type alias Model =
    { count : Int }


update : Msg -> Model -> Model
update msg model =
    case msg of
        Increment ->
            { model | count = min limit (model.count + 1) }

        Reset ->
            { model | count = 0 }


view model =
    div []
        [ button [ onClick Increment ] [ text "add" ]
        , text (String.fromInt model.count)
        ]


main =
    Browser.sandbox { init = { count = 0 }, update = update, view = view }
