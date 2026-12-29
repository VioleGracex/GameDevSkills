"""Compare supplied Render Lab JSON evidence without capturing or changing a game."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys


# Build identity is recorded, not held equal: testing a new build is the point.
REQUIRED_CONTEXT = (
    'scene', 'camera_route', 'resolution', 'graphics_api', 'gpu', 'unity_version',
    'quality', 'window_mode', 'cpu', 'os', 'driver', 'platform',
    'scripting_backend', 'render_scale', 'vsync', 'target_frame_rate',
    'display_hz', 'frame_generation', 'measurement_scope', 'sample_phase',
    'capture_tool', 'capture_settings', 'build_configuration',
)
IDENTITY_CONTEXT = {'build_id', 'run_id', 'timestamp', 'change_description'}
FORMATS = {
    'frame_samples': {'frame_ms': 'frame_interval', 'cpu_ms': 'cpu', 'gpu_ms': 'gpu'},
    'render_lab_raw': {'cpuFrameMs': 'cpu', 'cpuMainMs': 'cpu', 'cpuRenderMs': 'cpu',
                       'cpuPresentWaitMs': 'present_wait', 'gpuMs': 'gpu'},
    'render_lab_summary': {'cpu_summary_ms': 'cpu', 'gpu_summary_ms': 'gpu'},
}
STATS = ('mean', 'p95', 'p99')
LIMITS = [
    'Analysis of supplied evidence only; no new run or independent verification.',
    'CPU and GPU intervals overlap; never add their times or infer a bottleneck from averages.',
    'CPU present wait is an idle/synchronization observation, not GPU work or input latency.',
    'frame_ms endpoints and summary fps do not establish displayed or generated-frame throughput.',
    'No statistical significance or repeatability claim from a single pair of runs.',
    'Median, worker timelines, managed/native/VRAM memory and input latency are not established by these formats.',
]


def load_json(path):
    def reject_constant(value):
        raise ValueError(f'Non-finite JSON number: {value}')

    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result

    with Path(path).open(encoding='utf-8-sig') as stream:
        value = json.load(stream, parse_constant=reject_constant, object_pairs_hook=unique_pairs)
    if not isinstance(value, dict):
        raise ValueError('Expected a JSON object')
    return value


def missing(value):
    return value is None or isinstance(value, str) and not value.strip() or value == [] or value == {}


def same(a, b):
    # Unlike Python equality, false is not 0 and true is not 1.
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)


def number(value, zero=False):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and (value >= 0 if zero else value > 0))


def normalize(document, selected_run=None, context_additions=None):
    """Accept scanner reports or their metrics objects, preserving absent statistics."""
    metrics = document.get('metrics', document)
    if not isinstance(metrics, dict):
        metrics = {}
    context = metrics.get('context', {})
    if not isinstance(context, dict):
        raise ValueError('metrics.context must be an object')
    context = dict(context)
    if context_additions is not None:
        for key, value in context_additions.items():
            if key in context and not missing(context[key]) and not same(context[key], value):
                raise ValueError(f'Context supplement conflicts with recorded {key}')
            context[key] = value
    fmt = metrics.get('format')
    # Older scanner reports can lack format; infer only an unambiguous layout.
    channels = metrics.get('channels', {})
    if not isinstance(channels, dict):
        raise ValueError('metrics.channels must be an object')
    if not fmt:
        if 'frame_ms' in channels:
            fmt = 'frame_samples'
        elif 'cpuFrameMs' in channels:
            fmt = 'render_lab_raw'
        elif 'runs' in metrics:
            fmt = 'render_lab_summary'
    run_labels = {}
    reported_fps = metrics.get('average_fps')
    if fmt == 'render_lab_summary':
        runs = metrics.get('runs', [])
        if not isinstance(runs, list) or not runs:
            raise ValueError('Summary report has no runs')
        if selected_run is None:
            if len(runs) != 1:
                raise ValueError('Summary has multiple runs; select an explicit zero-based run index')
            selected_run = 0
        if not 0 <= selected_run < len(runs):
            raise ValueError('Summary run index out of range')
        run = runs[selected_run]
        if not isinstance(run, dict) or not isinstance(run.get('metrics'), dict):
            raise ValueError('Invalid summary run')
        values = run['metrics']
        channels = {'cpu_summary_ms': {'mean': values.get('cpuAvg'), 'p95': values.get('cpuP95')},
                    'gpu_summary_ms': {'mean': values.get('gpuAvg'), 'p95': values.get('gpuP95'),
                                       'p99': values.get('gpuP99')}}
        run_labels = run.get('labels', {})
        reported_fps = values.get('fps')
    elif selected_run is not None:
        raise ValueError('Run index applies only to summary reports')
    normalized = {}
    for channel, values in channels.items():
        if not isinstance(values, dict):
            raise ValueError(f'Invalid channel {channel}')
        if 'mean' in values and 'avg' in values and not same(values['mean'], values['avg']):
            raise ValueError(f'Conflicting mean/avg in {channel}')
        normalized[channel] = {stat: values.get(stat, values.get('avg') if stat == 'mean' else None)
                               for stat in STATS}
        normalized[channel]['zero_samples'] = values.get('zero_samples')
        normalized[channel]['maximum'] = values.get('maximum')
    findings = document.get('findings', [])
    if not isinstance(findings, list) or any(not isinstance(f, dict) for f in findings):
        raise ValueError('findings must be a list of objects')
    return dict(format=fmt, context=context, measured_frames=metrics.get('measured_frames'),
                warmup_frames=metrics.get('warmup_frames'), channels=normalized,
                selected_run=selected_run, summary_labels=run_labels,
                reported_fps=reported_fps, one_percent_low_fps=metrics.get('one_percent_low_fps'),
                original_protocol_flag=metrics.get('protocol_checks_passed', metrics.get('protocol_qualified')),
                source_finding_codes=[f.get('code') for f in findings],
                source_limits=metrics.get('limits', []))


def quality_result(review, baseline, candidate):
    if review is None:
        return dict(status='not_checked', issues=['quality_review_missing'], evidence=[])
    if not isinstance(review, dict):
        raise ValueError('Quality review must be an object')
    status = review.get('status')
    if status not in ('equivalent', 'degraded', 'not_checked'):
        raise ValueError('Quality status must be equivalent, degraded or not_checked')
    evidence = review.get('evidence', [])
    regressions = review.get('regressions', [])
    if (not isinstance(evidence, list) or any(not isinstance(s, str) or not s.strip() for s in evidence)
            or not isinstance(regressions, list) or any(not isinstance(s, str) or not s.strip() for s in regressions)):
        raise ValueError('Quality evidence/regressions must be lists of nonempty strings')
    issues = []
    for side, run in (('baseline', baseline), ('candidate', candidate)):
        if not run['context'].get('build_id') or review.get(side + '_build_id') != run['context']['build_id']:
            issues.append(side + '_quality_identity_unverified')
    if not evidence:
        issues.append('quality_evidence_missing')
    if status == 'equivalent' and (review.get('stills_checked') is not True or review.get('motion_checked') is not True):
        issues.append('quality_stills_or_motion_unchecked')
    if regressions:
        status = 'degraded'  # A green label cannot hide recorded quality loss.
    if status == 'equivalent' and issues:
        status = 'not_checked'
    return dict(status=status, issues=issues, evidence=evidence, regressions=regressions)


def compare(baseline_document, candidate_document, *, baseline_run=None, candidate_run=None,
            baseline_context=None, candidate_context=None, quality_review=None,
            relative_tolerance_percent=2.0, absolute_tolerance_ms=0.1):
    if not number(relative_tolerance_percent, zero=True) or not number(absolute_tolerance_ms, zero=True):
        raise ValueError('Tolerances must be finite and nonnegative')
    baseline = normalize(baseline_document, baseline_run, baseline_context)
    candidate = normalize(candidate_document, candidate_run, candidate_context)
    blockers = []

    def block(code, field, side='both'):
        blockers.append(dict(code=code, field=field, side=side))

    for side, run in (('baseline', baseline), ('candidate', candidate)):
        if run['format'] not in FORMATS:
            block('unsupported_or_missing_format', 'format', side)
        for field in REQUIRED_CONTEXT + ('build_id',):
            if missing(run['context'].get(field)):
                block('context_missing', field, side)
        if run['context'].get('sample_phase') != 'warm':
            block('not_a_verified_warm_run', 'sample_phase', side)
        for field, minimum in (('warmup_frames', 300), ('measured_frames', 1000)):
            value = run[field]
            if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
                block('protocol_count_missing_or_short', field, side)
        # A summary never establishes missing raw-frame tails, even with a green flag.
        if run['format'] == 'render_lab_summary':
            block('summary_cannot_establish_frame_tails', 'runs', side)
        if any(code in ('summary_percentiles_inconsistent', 'gpu_measurement_unavailable')
               for code in run['source_finding_codes']):
            block('source_metrics_warning', 'source_finding_codes', side)
    if baseline['format'] != candidate['format']:
        block('measurement_format_changed', 'format')
    for field in sorted((set(baseline['context']) | set(candidate['context'])) - IDENTITY_CONTEXT):
        a, b = baseline['context'].get(field), candidate['context'].get(field)
        if not same(a, b):
            block('context_changed_or_one_sided', field)
    channel_names = set(baseline['channels']) | set(candidate['channels'])
    for run in (baseline, candidate):
        required = set(FORMATS.get(run['format'], {}))
        if run['format'] == 'frame_samples':
            required = {'frame_ms'}  # CPU/GPU are optional, but never silently dropped.
        channel_names |= required
    rows = []
    channel_issues = []
    for channel in sorted(channel_names):
        issues = []
        group = FORMATS.get(baseline['format'], {}).get(channel, 'unknown')
        for side, run in (('baseline', baseline), ('candidate', candidate)):
            values = run['channels'].get(channel)
            if values is None:
                issues.append(dict(code='channel_missing', side=side))
                continue
            if channel not in FORMATS.get(run['format'], {}):
                issues.append(dict(code='channel_semantics_unknown', side=side))
            zero_allowed = group == 'present_wait'
            for stat in STATS:
                if not number(values[stat], zero=zero_allowed):
                    issues.append(dict(code='statistic_missing_or_invalid', side=side, statistic=stat))
            if number(values['p95'], zero=True) and number(values['p99'], zero=True) and values['p99'] < values['p95']:
                issues.append(dict(code='percentiles_inconsistent', side=side))
            if values['maximum'] is not None and (not number(values['maximum'], zero=zero_allowed)
                    or number(values['p99'], zero=True) and values['maximum'] < values['p99']):
                issues.append(dict(code='maximum_invalid_or_below_p99', side=side))
            if (number(values['maximum'], zero=zero_allowed) and number(values['mean'], zero=zero_allowed)
                    and values['maximum'] < values['mean']):
                issues.append(dict(code='maximum_below_mean', side=side))
            if run['format'] == 'render_lab_raw':
                count = values['zero_samples']
                frames = run['measured_frames']
                if (not isinstance(count, int) or isinstance(count, bool) or count < 0
                        or not isinstance(frames, int) or isinstance(frames, bool) or count > frames):
                    issues.append(dict(code='zero_count_missing_or_invalid', side=side))
                elif count and not zero_allowed:
                    issues.append(dict(code='zero_samples_unavailable_measurement', side=side))
        channel_issues.extend(dict(channel=channel, **issue) for issue in issues)
        rows.append(dict(channel=channel, group=group, unit='ms',
                         baseline=baseline['channels'].get(channel), candidate=candidate['channels'].get(channel),
                         issues=issues, changes=None))
    if not rows:
        block('metrics_missing', 'channels')
    comparable = not blockers and not channel_issues
    quality = quality_result(quality_review, baseline, candidate)
    # Favorable idle waits alone cannot establish more useful work or smoother frames.
    directions = set()
    if comparable:
        for row in rows:
            row['changes'] = {}
            for stat in STATS:
                a, b = row['baseline'][stat], row['candidate'][stat]
                delta = b - a
                threshold = max(absolute_tolerance_ms, abs(a) * relative_tolerance_percent / 100)
                direction = 'unchanged' if abs(delta) <= threshold else 'lower' if delta < 0 else 'higher'
                row['changes'][stat] = dict(delta_ms=delta, delta_percent=100 * delta / a if a else None,
                                            direction=direction)
                if row['group'] != 'present_wait':
                    directions.add(direction)
    if not comparable:
        verdict = 'incomparable'
    elif 'higher' in directions and 'lower' in directions:
        verdict = 'mixed_timing_changes'
    elif 'higher' in directions:
        verdict = 'timing_regression'
    elif 'lower' in directions:
        verdict = 'timing_reduction'
    else:
        verdict = 'within_tolerance'
    if quality['status'] == 'degraded':
        verdict = 'quality_regression' if comparable else 'incomparable_with_quality_regression'
    gain = comparable and verdict == 'timing_reduction' and quality['status'] == 'equivalent'
    present = {row['group'] for row in rows if row['baseline'] is not None and row['candidate'] is not None}
    unmeasured = ['worker_timeline', 'managed_memory', 'native_memory', 'vram', 'input_latency',
                  'displayed_frames', 'generated_frames', 'median_frame_time']
    unmeasured += [group for group in ('cpu', 'gpu', 'frame_interval') if group not in present]
    return dict(schema_version=1, tool='studio-kit-frame-performance', evidence_level='supplied_reports_only',
                comparable=comparable, verdict=verdict, gain_claim_allowed=gain,
                claim_scope='Supplied timing channels only; no displayed FPS, latency or memory claim.',
                quality=quality, blockers=blockers, channel_issues=channel_issues,
                tolerances=dict(relative_percent=relative_tolerance_percent, absolute_ms=absolute_tolerance_ms),
                baseline=baseline, candidate=candidate, channels=rows, unmeasured=unmeasured, limits=LIMITS)


def markdown(report):
    lines = ['# Supplied frame-performance evidence', '',
             f'Verdict: {report["verdict"]}; comparable: {report["comparable"]}; '
             f'quality: {report["quality"]["status"]}; timing gain claim allowed: {report["gain_claim_allowed"]}.',
             '', report['claim_scope'], '', '| Channel | Group | Statistic | Baseline ms | Candidate ms | Change |',
             '|---|---|---|---:|---:|---|']
    for row in report['channels']:
        for stat in STATS:
            a, b = (row[side].get(stat) if row[side] else None for side in ('baseline', 'candidate'))
            change = row['changes'][stat]['direction'] if row['changes'] else 'comparison blocked'
            lines.append(f'| {row["channel"]} | {row["group"]} | {stat} | {a} | {b} | {change} |')
    lines += ['', '## Missing or incompatible evidence', '']
    lines += ['- ' + json.dumps(issue, ensure_ascii=False) for issue in report['blockers'] + report['channel_issues']]
    lines += ['- Quality: ' + issue for issue in report['quality']['issues']]
    lines += ['- Quality regression: ' + item for item in report['quality'].get('regressions', [])]
    lines += ['', '## Unmeasured', '', ', '.join(report['unmeasured']), '', '## Limits', '']
    lines += ['- ' + limit for limit in report['limits']]
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--baseline-run', type=int, help='Explicit zero-based summary run index')
    parser.add_argument('--candidate-run', type=int, help='Explicit zero-based summary run index')
    parser.add_argument('--baseline-context', type=Path, help='Recorded metadata only; cannot override existing values')
    parser.add_argument('--candidate-context', type=Path)
    parser.add_argument('--quality-review', type=Path, help='Paired still/motion review, bound to both build IDs')
    parser.add_argument('--relative-tolerance-percent', type=float, default=2.0)
    parser.add_argument('--absolute-tolerance-ms', type=float, default=0.1)
    parser.add_argument('--format', choices=('json', 'markdown'), default='json')
    args = parser.parse_args(argv)
    try:
        report = compare(load_json(args.baseline), load_json(args.candidate),
                         baseline_run=args.baseline_run, candidate_run=args.candidate_run,
                         baseline_context=load_json(args.baseline_context) if args.baseline_context else None,
                         candidate_context=load_json(args.candidate_context) if args.candidate_context else None,
                         quality_review=load_json(args.quality_review) if args.quality_review else None,
                         relative_tolerance_percent=args.relative_tolerance_percent,
                         absolute_tolerance_ms=args.absolute_tolerance_ms)
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
              if args.format == 'json' else markdown(report))
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    return 0 if report['comparable'] else 1


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
