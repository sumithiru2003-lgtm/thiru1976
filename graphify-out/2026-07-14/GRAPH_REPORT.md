# Graph Report - thiru1976  (2026-07-14)

## Corpus Check
- 126 files · ~55,903 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1517 nodes · 2380 edges · 87 communities (73 shown, 14 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 133 edges (avg confidence: 0.57)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0bf783a4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- README.md
- models.py
- Output187Formatter
- errors.py
- contracts.py
- enums.py
- logger.py
- Input137Parser
- ParserError
- Settings
- __init__.py
- __init__.py
- __init__.py
- __init__.py
- cleveland-cliffs-enrichment
- AuditRepository
- LineageRepository
- test_run_repository.py
- BaseRepository
- RecordRepository
- RunRepository
- T
- RunStageRepository
- RunStage
- record_repository.py
- ValidationResult
- ReferenceLookup
- RuleEvaluation
- ThresholdEvaluation
- Base
- __init__.py
- RuleRegistry
- OutputPackagingTool
- ThresholdEvaluator
- ParserError
- FixedLengthParserTool
- DefinitionRule
- ExceptionRoutingTool
- InputAcquisitionTool
- ReferenceLookupTool
- Input137Parser
- DomainWarehouseRule
- AuditRepository
- Any
- registry.py
- RunCoordinationError
- AGT01IntakeValidationAgent
- RunCoordinator
- ParserError
- Exception
- ._create_run
- __init__.py
- __init__.py
- runs.py
- RulesMappingTool
- SecurityHeadersMiddleware
- BaseModel
- Settings
- .list_lineage
- OrderedRuleResults
- execute_run
- ._link_rerun_lineage
- .get_run
- .__init__
- .__init__
- RunDetail.tsx
- .__init__
- ThresholdScoringTool
- health
- __init__.py
- ApiClient
- App.tsx
- .parse_111_reference
- __init__.py
- Layout.tsx
- __init__.py
- ParserError
- biome.json
- Task 7 Verification Summary
- ThresholdEvaluator
- compilerOptions
- App.tsx
- tsconfig.json

## God Nodes (most connected - your core abstractions)
1. `RecordRepository` - 39 edges
2. `BaseRepository` - 32 edges
3. `User` - 30 edges
4. `RunCoordinator` - 28 edges
5. `Base` - 24 edges
6. `StageMachine` - 24 edges
7. `RunRepository` - 23 edges
8. `AuthService` - 23 edges
9. `AGT02ReferenceEnrichmentAgent` - 20 edges
10. `ProcessingRun` - 20 edges

## Surprising Connections (you probably didn't know these)
- `test_validate_record_invalid_length()` --indirect_call--> `ValidationResult`  [INFERRED]
  tests/test_agents/test_agt01_intake_validation.py → app/domain/contracts.py
- `test_validate_record_valid()` --indirect_call--> `ValidationResult`  [INFERRED]
  tests/test_agents/test_agt01_intake_validation.py → app/domain/contracts.py
- `test_enrich_record_with_reference_key()` --indirect_call--> `EnrichedRecord`  [INFERRED]
  tests/test_agents/test_agt02_reference_enrichment.py → app/domain/contracts.py
- `test_enrich_record_without_reference_key()` --indirect_call--> `EnrichedRecord`  [INFERRED]
  tests/test_agents/test_agt02_reference_enrichment.py → app/domain/contracts.py
- `session()` --calls--> `ProcessingRun`  [EXTRACTED]
  tests/test_repositories/test_record_repository.py → app/domain/models.py

## Import Cycles
- None detected.

## Communities (87 total, 14 thin omitted)

### Community 0 - "README.md"
Cohesion: 0.05
Nodes (43): 1. Clone the repository, 2. Start the application, 3. Access the application, 4. Login with default credentials, 5. Stop the application, Adding new API endpoints, Adding new rules, AGT-01: Intake Validation (+35 more)

### Community 1 - "models.py"
Cohesion: 0.07
Nodes (27): 1. Dashboard.tsx, 2. MetricsGrid.tsx, 3. RunTable.tsx, Acceptance Checks, API Calls, API Integration, Backend Schema Alignment, Color Consistency (+19 more)

### Community 2 - "Output187Formatter"
Cohesion: 0.08
Nodes (25): dependencies, clsx, react, react-dom, react-router-dom, tailwind-merge, devDependencies, autoprefixer (+17 more)

### Community 3 - "errors.py"
Cohesion: 0.11
Nodes (23): AuthorizationError, EnrichmentError, FileAcquisitionError, Custom exception classes for domain errors., Raised when record validation fails., Raised when record structure is invalid., Raised when reference lookup fails., Raised when rule execution fails. (+15 more)

### Community 4 - "contracts.py"
Cohesion: 0.12
Nodes (19): AGT05AuditDownstreamAgent, AGT-05: Audit and Downstream Agent.  Responsible for publishing audit events, cr, Publish lineage metadata with SCD Type 2 support.          Args:             con, AGT-05 Audit and Downstream Agent.      Role: Audit Logging and Lineage Metadata, Publish audit events for complete record processing context.          Args:, AuditEnvelope, InputFileDescriptor, LineageEnvelope (+11 more)

### Community 5 - "enums.py"
Cohesion: 0.05
Nodes (57): ChangeType, Disposition, EventType, LookupStatus, Domain enums for status, disposition, role, and other categorical values., Processing run status values., Stage execution status values., Processing stage names. (+49 more)

### Community 6 - "logger.py"
Cohesion: 0.16
Nodes (15): get_logger(), log_access_event(), log_processing_event(), log_stage_event(), Any, Structured JSON console logger., Log an access event with structured context.      Args:         logger: Logger i, Custom formatter for structured JSON logging. (+7 more)

### Community 7 - "Input137Parser"
Cohesion: 0.07
Nodes (23): Session, Initialize AGT-04 with exception and output tools and repository dependencies., ExceptionClassification, ExceptionRoutingTool, Any, MCP-T06: Exception routing tool., Group exceptions by disposition.                  Args:             exceptions:, Group exceptions by category.                  Args:             exceptions: Lis (+15 more)

### Community 8 - "ParserError"
Cohesion: 0.08
Nodes (23): Tests for RecordRepository., Test creating a rule evaluation., Test creating a threshold evaluation., Create test database session., Test creating an output record., Test batch inserting records., Create RecordRepository instance., Test creating an input record. (+15 more)

### Community 9 - "Settings"
Cohesion: 0.08
Nodes (21): EX01Rule, EX02Rule, EX03Rule, EX04Rule, EX05Rule, EX06Rule, EX07Rule, EX08Rule (+13 more)

### Community 15 - "AuditRepository"
Cohesion: 0.20
Nodes (11): login(), Session, Authenticate user and return JWT token.      Args:         request: Login reques, Config, LoginRequest, LoginResponse, Authentication request and response schemas., User response schema (excludes password_hash). (+3 more)

### Community 16 - "LineageRepository"
Cohesion: 0.17
Nodes (11): LineageFlow(), LineageFlowProps, DispositionInfo, EnrichmentInfo, LineageInfo, RecordTrace(), RecordTraceDetail, RuleOutcomeInfo (+3 more)

### Community 17 - "test_run_repository.py"
Cohesion: 0.11
Nodes (17): Tests for RunRepository., Test retrieving stages for a run., Create test database session., Create RunRepository instance., Test creating a processing run., Test retrieving a run., Test updating run status., Test updating run metrics. (+9 more)

### Community 18 - "BaseRepository"
Cohesion: 0.08
Nodes (24): API calls return 404, API Endpoints Used, API Integration, Authentication Flow, Available Routes, Backend Integration, Build fails with "Cannot find module", Cleveland-Cliffs Order Hold Enrichment - Frontend (+16 more)

### Community 19 - "RecordRepository"
Cohesion: 0.10
Nodes (16): Repository for audit events., BaseRepository, Session, Base repository with common CRUD operations., Batch insert multiple records.          Args:             records: List of dicti, Count records matching filters.          Args:             filters: Dictionary o, Base repository with common CRUD operations., Initialize repository with model and session.          Args:             model: (+8 more)

### Community 20 - "RunRepository"
Cohesion: 0.09
Nodes (20): Run stage entry/exit tracking., RunStage, Session, Repository for processing runs and run stages., List processing runs with optional filtering and pagination.          Args:, Repository for processing run operations., Create a new run stage entry.          Args:             run_id: Run identifier, Initialize run repository.          Args:             session: Database session (+12 more)

### Community 21 - "T"
Cohesion: 0.12
Nodes (15): Acceptance Checks, Backend Verification (Completed), Bug Fixed During Verification, Completed in Current Environment, Configuration File Consistency (Completed), Credential Consistency Verification (Completed), Deferred (Node.js Not Available), Files Created (+7 more)

### Community 22 - "RunStageRepository"
Cohesion: 0.08
Nodes (21): MAP01Rule, MAP02Rule, MAP03Rule, MAP04Rule, MAP05Rule, MAP06Rule, MAP07Rule, MAP08Rule (+13 more)

### Community 23 - "RunStage"
Cohesion: 0.12
Nodes (13): AuditEvent, AuditLineageTool, Any, MCP-T07: Audit and lineage logging tool., Create user access event.                  Args:             event_type: Event t, Create record-level processing event.                  Args:             event_t, Serialize audit event for persistence.                  Args:             event:, Get all emitted events. (+5 more)

### Community 24 - "record_repository.py"
Cohesion: 0.05
Nodes (53): get_audit_detail(), Session, Get audit and metadata publication detail for a run.      Args:         run_id:, get_record_trace(), Session, Get full record processing trace.      Args:         trace_id: Record trace iden, AuditEvent, Base (+45 more)

### Community 25 - "ValidationResult"
Cohesion: 0.16
Nodes (9): Any, Registry for all rule families with deterministic execution order., Initialize rules in deterministic order: EX -> MAP -> TS -> DEF -> DOM-WH., Get all rules in execution order.                  Returns:             List of, Get rules grouped by family.                  Returns:             Dict mapping, Evaluate all rules against an enriched record in deterministic order., Get a specific rule by its ID.                  Args:             rule_id: Rule, Get list of rule IDs in execution order.                  Returns:             L (+1 more)

### Community 26 - "ReferenceLookup"
Cohesion: 0.07
Nodes (32): list_exceptions(), Session, Get paginated exception queue with filtering.      Args:         page: Page numb, execute_run(), get_run_detail(), list_runs(), Session, Run management API endpoints. (+24 more)

### Community 27 - "RuleEvaluation"
Cohesion: 0.11
Nodes (12): Any, Map of threshold evaluations., Get specific threshold outcome by ID., Check if any threshold failed., Check if any threshold triggered review., Check if all thresholds passed., MCP-T05: Threshold scoring for TH-01 and TH-02.          Responsibilities:     -, Evaluate thresholds based on rule outcomes.                  Args:             s (+4 more)

### Community 28 - "ThresholdEvaluation"
Cohesion: 0.14
Nodes (13): LineageRecord, MetadataPublicationReceipt, MetadataPublicationTool, Any, MCP-T09: Metadata publication tool., Compute state hash from snapshot for change detection.                  Args:, Generate unique publication ID., Serialize lineage record for persistence.                  Args:             lin (+5 more)

### Community 29 - "Base"
Cohesion: 0.14
Nodes (11): Any, Timestamp validation rules (TS-01 through TS-03)., TS-03: Validate reference timestamp freshness., Evaluate the timestamp rule against an enriched record.                  Args:, TS-01: Validate created timestamp presence and format., TS-02: Validate modified timestamp consistency., Base class for timestamp validation rules., TimestampRule (+3 more)

### Community 31 - "RuleRegistry"
Cohesion: 0.12
Nodes (15): Tests for rule registry and execution., Test disposition determination from rules and thresholds., Test retrieving specific rule by ID., Test getting rules grouped by family., Test rules are ordered correctly: EX -> MAP -> TS -> DEF -> DOM-WH., Test evaluating a record through all rules., Test rule registry initializes with all rule families., Test TH-01 threshold evaluation (exclusion > 25%). (+7 more)

### Community 32 - "OutputPackagingTool"
Cohesion: 0.11
Nodes (14): ExceptionRepository, Session, List review-required exceptions.          Args:             limit: Maximum numbe, Repository for exception classification operations., List blocked exceptions.          Args:             limit: Maximum number of exc, Count exceptions by disposition.          Args:             disposition: Disposi, Initialize exception repository.          Args:             session: Database se, Count exceptions by category.          Args:             category: Category to c (+6 more)

### Community 33 - "ThresholdEvaluator"
Cohesion: 0.11
Nodes (18): AGT03RulesThresholdAgent, AGT-03: Rules and Threshold Agent.  Responsible for executing all 22 rules in de, Determine disposition based on rule and threshold outcomes.          Logic:, AGT-03 Rules and Threshold Agent.      Role: Business Rules Validation and Thres, Evaluate enriched record through all rules and thresholds.          Args:, AGT04OutputExceptionAgent, AGT-04: Output and Exception Agent.  Responsible for classifying disposition, cr, AGT-04 Output and Exception Agent.      Role: Disposition Classification and Out (+10 more)

### Community 34 - "ParserError"
Cohesion: 0.09
Nodes (21): Auth Integration ✓, Code Quality, Colors (All Match ✓), Component Architecture, Cross-Component Consistency, Deferred Verification (Node.js Required), Files Created, Files Modified (+13 more)

### Community 35 - "FixedLengthParserTool"
Cohesion: 0.07
Nodes (21): Session, Initialize AGT-01 with MCP tool adapters and repository dependencies.          A, InputAcquisitionTool, InputFileDescriptor, Any, MCP-T01: Input file acquisition tool., Read entire file as bytes.                  Args:             file_descriptor: A, MCP-T01: Input acquisition tool for 137-byte fixed-format files.          Respon (+13 more)

### Community 36 - "DefinitionRule"
Cohesion: 0.17
Nodes (9): DEF01Rule, DEF02Rule, DefinitionRule, Any, Definition validation rules (DEF-01 through DEF-02)., Evaluate the definition rule against an enriched record.                  Args:, DEF-01: Validate record definition completeness., DEF-02: Validate reference definition alignment. (+1 more)

### Community 37 - "ExceptionRoutingTool"
Cohesion: 0.12
Nodes (15): DispositionInfo, EnrichmentInfo, LineageInfo, Record trace request and response schemas., Source record schema., Validation information schema., Enrichment information schema., Rule outcome information schema. (+7 more)

### Community 38 - "InputAcquisitionTool"
Cohesion: 0.13
Nodes (21): AGT02ReferenceEnrichmentAgent, AGT-02: Reference Enrichment Agent.  Responsible for 111-byte VSAM reference loo, Apply mapping transformations from reference attributes.          Args:, Derive computed attributes from source, reference, and mapped data.          Arg, AGT-02 Reference Enrichment Agent.      Role: Reference Data Integration Special, Enrich input record with 111-byte VSAM reference data.          Args:, EnrichedRecord, Input137Record (+13 more)

### Community 39 - "ReferenceLookupTool"
Cohesion: 0.14
Nodes (11): Session, Initialize AGT-02 with reference lookup tool and repository dependencies., Any, MCP-T03: Reference lookup tool., Load reference data into cache from file.                  Args:             ref, MCP-T03: Reference lookup for 111-byte VSAM reference records.          Responsi, Lookup reference record by key.                  Args:             reference_key, Result of 111-byte reference lookup. (+3 more)

### Community 40 - "Input137Parser"
Cohesion: 0.19
Nodes (8): Input137Parser, ValidationResult, Parse and validate a single 137-byte record.          Args:             raw_reco, Initialize the 137-byte input parser., Split file content into 137-byte records.          Args:             file_conten, Validate 137-byte record structural integrity.          Args:             raw_re, Parser for 137-byte fixed-length input records.      This parser validates and e, Extract source attributes from validated 137-byte record.          Args:

### Community 41 - "DomainWarehouseRule"
Cohesion: 0.20
Nodes (7): DomainWarehouseRule, DOMWH01Rule, Any, Domain warehouse validation rule (DOM-WH-01)., Evaluate the domain warehouse rule against an enriched record., DOM-WH-01: Validate domain warehouse readiness and compatibility., Base class for domain warehouse validation rules.

### Community 42 - "AuditRepository"
Cohesion: 0.11
Nodes (18): App.tsx Integration ✓, Auth Context Integration ✓, Colors Match ✓, Component Implementation Status, Cross-Page Consistency Check ✓, ✅ Header.tsx, Interactive States ✓, Known Deviations from Wireframe (+10 more)

### Community 43 - "Any"
Cohesion: 0.15
Nodes (13): Config, ExceptionListResponse, ExceptionQueueItem, Exception queue request and response schemas., Exception queue item schema., Paginated exception list response., API request and response schemas., Complete record trace detail schema. (+5 more)

### Community 44 - "registry.py"
Cohesion: 0.14
Nodes (12): AuditRepository, Session, Repository for audit event operations., List all audit events for a run.          Args:             run_id: Run identifi, List all audit events for a trace.          Args:             trace_id: Trace id, Initialize audit repository.          Args:             session: Database sessio, List access audit events.          Args:             user_id: Filter by user ID, Batch insert audit events.          Args:             events: List of event dict (+4 more)

### Community 45 - "RunCoordinationError"
Cohesion: 0.20
Nodes (5): Create a new processing run.          Args:             source_identifier: Sourc, Transition run to a new status.          Args:             run_id: Processing ru, Create a new stage record.          Args:             run_id: Processing run ide, Mark a stage as completed.          Args:             run_id: Processing run ide, Execute complete processing run from intake through audit publication.

### Community 46 - "AGT01IntakeValidationAgent"
Cohesion: 0.14
Nodes (17): AGT01IntakeValidationAgent, ValidationResult, AGT-01: Intake Validation Agent.  Responsible for ingesting 137-byte input files, Validate structural integrity of a 137-byte raw record.          Args:, AGT-01 Intake Validation Agent.      Role: File Intake and Structural Validation, Ingest 137-byte input file and create validated input records.          Args:, Structural validation outcome., ValidationResult (+9 more)

### Community 47 - "RunCoordinator"
Cohesion: 0.18
Nodes (10): Config, Run-related request and response schemas., Stage information schema., Run execution request schema., Run execution response schema., Paginated run list response., RunExecuteRequest, RunExecuteResponse (+2 more)

### Community 49 - "Exception"
Cohesion: 0.05
Nodes (49): Authentication API endpoints., get_auth_service(), get_current_user(), Session, API dependencies for dependency injection., Get auth service instance.      Args:         session: Database session      Ret, Get current authenticated user from JWT token.      Args:         credentials: H, AuthenticationError (+41 more)

### Community 50 - "._create_run"
Cohesion: 0.20
Nodes (6): Session, Initialize AGT-03 with rules and threshold tools and repository dependencies., Get rules grouped by family.                  Returns:             Dict mapping, MCP-T04: Rules execution and mapping tool.          Responsibilities:     - Exec, Get list of all rule IDs in execution order.                  Returns:, RulesMappingTool

### Community 53 - "runs.py"
Cohesion: 0.31
Nodes (8): AccessEvent, AuditEvent, AuditRunDetail, MetadataPublication, Audit and lineage request and response schemas., Metadata publication schema., Audit run detail response schema., BaseModel

### Community 54 - "RulesMappingTool"
Cohesion: 0.20
Nodes (10): BACKEND_PORT, check_prerequisites(), CORS_ORIGINS, DATABASE_URL, FRONTEND_PORT, JWT_SECRET, LOG_LEVEL, portable_sed() (+2 more)

### Community 55 - "SecurityHeadersMiddleware"
Cohesion: 0.20
Nodes (8): API middleware for CORS and security headers., Setup CORS middleware.      Args:         app: FastAPI application         allow, Middleware to add security headers to responses., Add security headers to response.          Args:             request: HTTP reque, SecurityHeadersMiddleware, setup_cors(), BaseHTTPMiddleware, Request

### Community 56 - "BaseModel"
Cohesion: 0.22
Nodes (8): AuditEvent, AuditEvents(), AuditEventsProps, AccessEvent, AuditEvent, AuditLineage(), AuditRunDetail, MetadataPublication

### Community 57 - "Settings"
Cohesion: 0.22
Nodes (7): get_settings_cached(), Parse comma-separated CORS origins into a list., Validate that required settings are present.                  Should be called a, Application settings loaded from environment variables., Get cached settings instance., Settings, BaseSettings

### Community 58 - ".list_lineage"
Cohesion: 0.11
Nodes (18): Build 187-byte output record for auto-complete records only.          Args:, Output187Record, Fixed-length 187-byte output record., Return the formatted 187-byte record., Complete rule and threshold evaluation results., Check if record is eligible for output generation., RuleDecisionSnapshot, OutputFormattingError (+10 more)

### Community 59 - "OrderedRuleResults"
Cohesion: 0.32
Nodes (5): OrderedRuleResults, Any, Execute rules against enriched record in deterministic order.                  A, Execute specific rules by ID.                  Args:             record: Enriche, Ordered results from rule execution.

### Community 60 - "execute_run"
Cohesion: 0.09
Nodes (15): Session, Initialize AGT-05 with audit and metadata tools and repository dependencies., Session, Initialize rerun manager with database session and dependencies.          Args:, LineageRepository, Session, Repository for lineage metadata operations., List all lineage metadata for a run.          Args:             run_id: Run iden (+7 more)

### Community 61 - "._link_rerun_lineage"
Cohesion: 0.33
Nodes (3): Detect if there is a material change between original and rerun state., Initiate an approved rerun for a previous processing run.          Args:, Link rerun lineage records to original run records.          Args:             o

### Community 62 - ".get_run"
Cohesion: 0.25
Nodes (6): DataQualityMetrics, IssueCategory, RunListResponse, RunSummary, StewardshipSummary(), RequestOptions

### Community 63 - ".__init__"
Cohesion: 0.20
Nodes (9): ExceptionFilters(), ExceptionFiltersProps, ExceptionListResponse, ExceptionMetrics, ExceptionQueue(), ExceptionQueueItem, ExceptionQueueItem, ExceptionTable() (+1 more)

### Community 65 - "RunDetail.tsx"
Cohesion: 0.29
Nodes (6): RunDetail, RunSummary, StageInfo, StageInfo, StageTimeline(), StageTimelineProps

### Community 66 - ".__init__"
Cohesion: 0.09
Nodes (21): compilerOptions, allowImportingTsExtensions, baseUrl, isolatedModules, jsx, lib, module, moduleDetection (+13 more)

### Community 67 - "ThresholdScoringTool"
Cohesion: 0.25
Nodes (7): Tests for RunCoordinator., Create in-memory database session for testing., Test run coordinator can be initialized., Test creating a new processing run., session(), test_create_run(), test_run_coordinator_initialization()

### Community 68 - "health"
Cohesion: 0.08
Nodes (32): Audit and lineage API endpoints., get_db(), Get database session.      Yields:         SQLAlchemy session, Require authentication for protected endpoints.      Args:         current_user:, require_auth(), Exception queue API endpoints., API package for REST endpoints., Record trace API endpoints. (+24 more)

### Community 71 - "App.tsx"
Cohesion: 0.36
Nodes (4): App(), LoginPage(), RequireAuth(), RequireAuthProps

### Community 72 - ".parse_111_reference"
Cohesion: 0.17
Nodes (10): ParserError, Raised when parsing fails., Adapter for 111-byte fixed-length VSAM reference records., Adapter for 111-byte fixed-length VSAM reference records.      This adapter pars, Initialize the 111-byte reference adapter., Validate that reference record is exactly 111 bytes.          Args:, Parse 111-byte reference record into attribute dictionary.          Args:, Look up reference data by key.          Args:             reference_key: Key to (+2 more)

### Community 74 - "Layout.tsx"
Cohesion: 0.38
Nodes (4): Header(), Layout(), LayoutProps, Sidebar()

### Community 75 - "__init__.py"
Cohesion: 0.20
Nodes (6): Rules engine for order hold enrichment., Rule registry with ordered execution., Threshold evaluators (TH-01 and TH-02)., MCP tool adapters for order hold enrichment workflow., MCP-T04: Rules mapping and execution tool., MCP-T05: Threshold scoring tool.

### Community 78 - "biome.json"
Cohesion: 0.10
Nodes (20): files, ignore, ignoreUnknown, formatter, enabled, indentStyle, quoteStyle, javascript (+12 more)

### Community 79 - "Task 7 Verification Summary"
Cohesion: 0.11
Nodes (17): Acceptance Criteria Status, API Client Verification, Auth Context Verification, Build Configuration, Color Verification, File Structure Completeness, Login Form Verification, LoginPage Design Elements (from wireframe_login.html) (+9 more)

### Community 81 - "ThresholdEvaluator"
Cohesion: 0.20
Nodes (9): Any, Evaluate both TH-01 and TH-02 thresholds.                  Args:             rul, Determine record disposition based on rules and thresholds.                  Arg, Evaluate TH-01: Exclusion percentage > 25%.                  Args:             r, Evaluate TH-02: UNKNOWN percentage > 10%.                  Args:             rul, Evaluates threshold conditions TH-01 and TH-02., ThresholdEvaluator, Test TH-02 threshold evaluation (UNKNOWN > 10%). (+1 more)

### Community 82 - "compilerOptions"
Cohesion: 0.15
Nodes (12): compilerOptions, allowSyntheticDefaultImports, lib, module, moduleResolution, noEmit, noUnusedLocals, noUnusedParameters (+4 more)

### Community 85 - "App.tsx"
Cohesion: 0.13
Nodes (12): Dashboard(), DashboardMetrics, RunListResponse, RunSummary, DashboardMetrics, MetricCardProps, MetricsGrid(), MetricsGridProps (+4 more)

### Community 86 - "tsconfig.json"
Cohesion: 0.29
Nodes (6): compilerOptions, baseUrl, paths, files, @/*, references

## Knowledge Gaps
- **252 isolated node(s):** `Config`, `Config`, `Config`, `$schema`, `enabled` (+247 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RecordRepository` connect `record_repository.py` to `ThresholdEvaluator`, `FixedLengthParserTool`, `InputAcquisitionTool`, `ReferenceLookupTool`, `Input137Parser`, `ParserError`, `AGT01IntakeValidationAgent`, `._create_run`, `RecordRepository`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Why does `AuditRepository` connect `registry.py` to `record_repository.py`, `RecordRepository`, `contracts.py`, `execute_run`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Why does `BaseRepository` connect `RecordRepository` to `OutputPackagingTool`, `registry.py`, `RunRepository`, `record_repository.py`, `execute_run`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `RecordRepository` (e.g. with `AGT01IntakeValidationAgent` and `AGT02ReferenceEnrichmentAgent`) actually correct?**
  _`RecordRepository` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `BaseRepository` (e.g. with `AuditRepository` and `Base`) actually correct?**
  _`BaseRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 13 inferred relationships involving `RunCoordinator` (e.g. with `RerunManager` and `AGT01IntakeValidationAgent`) actually correct?**
  _`RunCoordinator` has 13 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Cleveland-Cliffs Agentic Order Hold Enrichment MVP.`, `Agent modules for the five-stage workflow.`, `AGT-01: Intake Validation Agent.  Responsible for ingesting 137-byte input files` to the rest of the system?**
  _754 weakly-connected nodes found - possible documentation gaps or missing edges._