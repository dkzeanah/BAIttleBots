# Custom Menu Files

This directory contains the profile-based menu system for the Geodesic Dome Builder.

## Structure

### `/profiles/`
Loadable configuration profiles that define behavior for different use cases.
- `default.json` - Base configuration
- Custom profiles can be created and loaded dynamically

### `/buckets/`
Information categorization system with specialized collectors:

#### `/buckets/context/`
Contextual information gathered during sessions
- Runtime context
- User preferences
- Session history

#### `/buckets/instructions/`
Sparse input entries that serve as prompts
- User instructions
- Command intents
- Partial specifications

#### `/buckets/patterns/`
Recognized patterns from user behavior and data
- Usage patterns
- Design patterns
- Optimization patterns

#### `/buckets/analysis/`
Analytical results and insights
- Cost analysis
- Performance metrics
- Recommendations

#### `/buckets/settings/`
Configuration overrides and customizations
- User settings
- Material preferences
- Default values

#### `/buckets/seeds/`
Evergreen foundational information
- Base templates
- Core concepts
- Reference data

### `/menus/`
Menu definitions and navigation structures

### `/templates/`
Reusable templates for domes, panels, and configurations

## Usage

Profiles are loaded at runtime and can be switched dynamically. Each bucket type has its own collection strategy and processing rules defined by the discriminator system.
