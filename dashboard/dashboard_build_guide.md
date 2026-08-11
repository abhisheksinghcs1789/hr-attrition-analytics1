##  Suggested calculated fields

```
Attrition Flag: IF [attrition] = "Yes" THEN 1 ELSE 0 END
Attrition Rate: SUM([Attrition Flag]) / COUNT([employee_id])
```

##  Story to tell on the dashboard
1. # **Headline**: "X% overall attrition — driven mainly by overtime and low job satisfaction, not department."

2. # **Statistical backing**: overtime and monthly income both showed a statistically significant relationship with attrition (see `outputs/statistical_test_results.txt`) — department did not.

3. # **Where to act**: the High flight-risk employee list (from the scored CSV) gives HR a concrete list to prioritize for retention conversations.
