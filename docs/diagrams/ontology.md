# Ontology diagram

GitHub shows this as a picture. Boxes are classes; arrows are object properties.
In brackets: the DUL class we align to.

```mermaid
classDiagram
    direction LR
    class TaleType["TaleType (dul:Description)"] {
      typeCode
      numberOfVariants
    }
    class TaleIndex["TaleIndex: ATU / TTV / Ikeda"]
    class Tale["Tale (dul:InformationObject)"] {
      originalTitle
      summary
    }
    class Country
    class Record["Record (dul:InformationRealization)"] {
      positionInCollection
    }
    class Collection
    class Agent["Agent: Person / Group"] {
      birthYear
      deathYear
    }
    class TimeInterval {
      startYear
      endYear
      dateLabel
    }
    class RealPlace
    class Character["Character: Human / Animal / Plant / SupernaturalBeing / PersonifiedThing"]
    class NarrativeRole["NarrativeRole (Propp): Hero, Villain, Helper, Donor, Princess, FalseHero, Dispatcher"]
    class CharacterKind["CharacterKind (skos:Concept)"]
    class FolkFigure
    class PlotEvent["PlotEvent (dul:Event)"] {
      result
    }
    class EventType
    class StoryObject["StoryObject / MagicObject"]
    class StoryPlace

    Tale --> TaleType : isVersionOf
    Tale ..> TaleType : isRelatedTo (weak)
    TaleType --> TaleType : correspondsTo
    TaleType --> TaleIndex : inIndex
    Tale --> Country : fromCountry (functional)
    Tale --> Record : hasRecord
    Record --> Agent : collectedBy
    Record --> Collection : inCollection
    Record --> TimeInterval : hasTime
    Record --> RealPlace : recordedIn
    RealPlace --> RealPlace : isPartOf (transitive)
    Country --|> RealPlace
    Tale --> Character : hasCharacter
    Character --> NarrativeRole : playsRole
    Character --> CharacterKind : hasKind
    Character --> FolkFigure : portrays
    Tale --> PlotEvent : hasEvent / hasEnding
    Tale --> StoryObject : hasObject
    PlotEvent --> EventType : eventType
    PlotEvent --> Character : hasAgent / hasPatient
    PlotEvent --> StoryObject : usesObject
    PlotEvent --> StoryPlace : takesPlaceIn
```

## Example: one Cinderella version in the graph

```mermaid
flowchart LR
    KK["Kül kedisi<br/>(Tale)"] -- isVersionOf --> T60["TTV 60"]
    KK -- isVersionOf --> A510["ATU 510A Cinderella"]
    T60 -- correspondsTo --> A510
    KK -- fromCountry --> TR["Turkey"]
    KK -- hasRecord --> R["Record: Tezel, İstanbul pp. 51–57"]
    R -- recordedIn --> IST["İstanbul"] -- isPartOf --> TR
    KK -- hasCharacter --> COW["the cow<br/>(Animal, kind: cow)"]
    COW -- playsRole --> H["Helper"]
    KK -- hasEvent --> E["event: gets magic help"]
    E -- hasAgent --> COW
    E -- usesObject --> CL["beautiful clothes<br/>(MagicObject)"]
    ASCH["Aschenputtel (DE)"] -- isVersionOf --> A510
```
