# Code Improvement Proposals (CIPs)

## Overview

Code Improvement Proposals (CIPs) are documents that describe proposed changes to the referia codebase. They serve as a way to document design decisions, track progress on implementation, and provide context for code changes.

## Process

1. **Create a New CIP**:
   - Copy the `cip_template.md` file
   - Name it `cipXXXX.md` where XXXX is the next number in sequence
   - Fill in the details of your proposal

2. **Review**:
   - Share the CIP with other developers for feedback
   - Update the CIP based on feedback

3. **Implementation**:
   - Update the CIP with implementation details
   - Mark tasks as complete in the Implementation Status section as you make progress

4. **Completion**:
   - Once all tasks are complete, mark the CIP as completed
   - Add a summary of the changes made

## CIP Status

Each CIP can have one of the following statuses:

- **Draft**: Initial proposal, subject to change
- **Accepted**: Proposal has been accepted and is ready for implementation
- **In Progress**: Implementation is underway
- **Completed**: Implementation is complete
- **Rejected**: Proposal has been rejected

## Current CIPs

- [CIP-0001](./cip0001.md): Comprehensive Test Suite Improvement and Fixes
- [CIP-0002](./cip0002.md): Sphinx Documentation and GitHub Workflow
- [CIP-0003](./cip0003.md): Pods dataset access via lynguine materialise (In Progress)
- [CIP-0004](./cip0004.md): Migrate package management from Poetry to uv (Proposed)
- [CIP-0005](./cip0005.md): 2011 F1 practice–qualifying dataset via datasets_mirror (In Progress)
- [CIP-0006](./cip0006.md): Kalinka et al. (2010) D. melanogaster hourglass expression via datasets_mirror (Implemented)
- [CIP-0007](./cip0007.md): Barenco et al. (2006) p53 five-gene extract via datasets_mirror (In Progress)
- [CIP-0008](./cip0008.md): Release workflow aligned with GPy: changelog, staged publish, release validation (In Progress)
- [CIP-0009](./cip0009.md): Pods 1.0.0: datasets as lynguine specifications (Proposed)
- [CIP-000A](./cip000A.md): CMU motion capture: fall back to datasets_mirror when mocap.cs.cmu.edu is unreachable (In Progress)

## Creating a Good CIP

A good CIP should:

1. Clearly state the problem being solved
2. Explain the proposed solution in detail
3. Consider alternative approaches
4. Address backward compatibility
5. Include a testing strategy
6. Provide a clear implementation plan
7. Consider potential drawbacks or risks 
