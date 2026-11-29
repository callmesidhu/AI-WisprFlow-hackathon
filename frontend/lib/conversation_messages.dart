import 'package:flutter/material.dart';

import 'design.dart';
import 'services/api.dart';

class ConversationMessage extends StatelessWidget {
  const ConversationMessage({super.key, required this.turn});

  final Json turn;

  @override
  Widget build(BuildContext context) {
    final worker = turn['role'] == 'worker';
    final label = worker ? context.t.yourTurn : context.t.assistantName;
    return Align(
      alignment: worker ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: BoxConstraints(
          maxWidth: (MediaQuery.sizeOf(context).width * .8).clamp(200, 640),
        ),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        margin: const EdgeInsets.only(bottom: 10),
        decoration: BoxDecoration(
          color: worker ? AshaColors.cream : AshaColors.white,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: AshaColors.borderSubtle),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(label, style: small),
            SelectableText(turn['text'] as String),
          ],
        ),
      ),
    );
  }
}

class ReviewDetails extends StatelessWidget {
  const ReviewDetails({super.key, required this.fields});

  final List<Json> fields;

  @override
  Widget build(BuildContext context) {
    final t = context.t;
    final labels = {
      'household': t.reviewHousehold,
      'visit': t.reviewVisit,
      'observations': t.observed,
      'action': t.reviewAction,
      'followup': t.reviewFollowup,
    };
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final field in fields)
          Container(
            margin: const EdgeInsets.only(bottom: 6),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              color: field['changed'] == true
                  ? AshaColors.confirmedBg
                  : AshaColors.bg,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${labels[field['key']] ?? t.details}${field['changed'] == true ? ' · ${t.updatedField}' : ''}',
                  style: small,
                ),
                SelectableText(
                  field['value'] as String,
                  style: const TextStyle(fontWeight: FontWeight.w600),
                ),
                if (field['previous'] != null)
                  Text(
                    '${t.previousValue} · ${field['previous']}',
                    style: small,
                  ),
              ],
            ),
          ),
      ],
    );
  }
}
