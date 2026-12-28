# Artificial Intelligence

Open **Operations Center → Artificial Intelligence** or go to `/#ai` after sign-in. Start with [the learner guide](USER_GUIDE.md#start-artificial-intelligence).

The course has 12 modules, 60 topics and six projects. Allow about 47 hours and 35 minutes. At 7–10 hours per week, plan for about five to seven weeks. There are no deadlines.

## Why the pathway branches

An operations team needs to define a decision before it selects a model. The first 20 topics use tickets, measurements and service incidents to teach that process. The foundation project asks you to choose a review policy and count missed incidents.

Pass that project to open four specializations. Start with any branch. Each branch ends with its own project. Complete all four projects to open the enterprise capstone.

| Specialization | Main question | Evidence to keep |
| --- | --- | --- |
| Machine learning and research | Does a model improve on a baseline? | Paired errors, an ablation and a test on new data |
| Deep learning and perception | Which checkpoint should we retain? | Gradients, training curves, validation errors and rollback results |
| LLM applications and agents | Can a support assistant justify its answer? | Retrieval trace, citations, abstention and approval tests |
| AI infrastructure and MLOps | Can the lab serve this workload safely? | Resource budget, throughput, release checks and recovery plan |

The capstone combines these decisions for a private Allsafe incident assistant. Review six candidate releases. Document the system, selection criteria, incident response and handover in the Knowledge Base.

## Research behind the course

These first-party materials informed the sequence and the exercises. The examples, synthetic data and assessments belong to the Allsafe scenario.

| Source | Application in this course |
| --- | --- |
| Microsoft [AI for Beginners](https://github.com/microsoft/AI-For-Beginners) and [ML for Beginners](https://github.com/microsoft/ML-For-Beginners) | Compare rules, search and learned models. Learn classification, regression and clustering before neural networks. |
| scikit-learn [common pitfalls](https://github.com/scikit-learn/scikit-learn/blob/main/doc/common_pitfalls.rst) and [model evaluation](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/model_evaluation.rst) | Separate training and validation. Measure errors against a baseline. Choose a metric that matches the operational cost. |
| PyTorch [basics](https://github.com/pytorch/tutorials/blob/main/beginner_source/basics/intro.py) and [optimization](https://github.com/pytorch/tutorials/blob/main/beginner_source/basics/optimization_tutorial.py) | Study tensors, gradients, learning rates and repeated weight updates. Check generalization before release. |
| Hugging Face [LLM course](https://github.com/huggingface/course/blob/main/chapters/en/_toctree.yml) and Microsoft [Generative AI for Beginners](https://github.com/microsoft/generative-ai-for-beginners) | Connect attention, tokens and embeddings to context limits, prompts, retrieval and evaluation. |
| Microsoft [AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) and Hugging Face [Agents course](https://github.com/huggingface/agents-course) | Control what an agent may read and do. Require evidence, a stop condition and human approval. |
| [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [Proxmox VE](https://github.com/proxmox/pve-docs/blob/master/qm.adoc) and [Google Colab](https://github.com/googlecolab/colabtools) | Compare local CPU inference, optional GPU placement and cloud notebooks. Check capacity before reserving resources. |
| [MLflow](https://github.com/mlflow/mlflow) | Track runs, compare versions and retain rollback evidence. |

## Scope of the evidence

**Model training** fits logistic regression in the browser. It uses 240 synthetic training tickets and 80 separate validation tickets. The validation set guides threshold selection. It cannot provide an independent final estimate after repeated tuning.

The learning units provide 66 short Python experiments. Each unit has five precomputed input settings, a worked example and a separate task. The Python and Jupyter downloads let you change the inputs and code. Advanced experiments isolate one mechanism at a time. A small attention calculation demonstrates weighting. It does not train a production language model.

The server grades 180 topic questions and 48 project questions. Submit all answers. Pass a topic with 3/3 or a project with at least 7/8. The learner checks the project artifacts separately. No API key, model download, GPU or paid cloud account is required.

## Course and assessment inventory

### AI foundations

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 1 | Rules, predictions and human decisions | tickets for review | 25 | 3 |
| 2 | Python records and aggregation | events | 25 | 3 |
| 3 | Missing values and duplicate keys | known jobs | 25 | 3 |
| 4 | Distributions and robust statistics | median ms | 25 | 3 |
| 5 | Probability and sampling | percent of sample | 25 | 3 |
| 6 | Vectors and weighted features | priority points | 25 | 3 |
| 7 | Matrices and batch inference | maximum score | 25 | 3 |
| 8 | Derivatives and gradient descent | updated weight | 25 | 3 |
| 9 | Training, validation and test splits | training mean | 25 | 3 |
| 10 | Baselines and class imbalance | majority accuracy percent | 25 | 3 |
| 11 | Linear regression | predicted minutes | 25 | 3 |
| 12 | Logistic classification | escalations | 25 | 3 |
| 13 | Confusion matrices and recall | recall percent | 25 | 3 |
| 14 | Residuals and loss functions | mean absolute error | 25 | 3 |
| 15 | Nearest neighbors and distance | neighbor delay in minutes | 25 | 3 |
| 16 | Clustering without labels | nearest center | 25 | 3 |
| 17 | Decision trees and interpretable rules | jobs routed | 25 | 3 |
| 18 | Neural networks and activation | activation | 25 | 3 |
| 19 | Fairness, privacy and model documentation | recall gap in percentage points | 25 | 3 |
| 20 | Search, planning and constraints | lowest total minutes | 25 | 3 |
| INC-AI-001 | Triage the overnight queue | penalty points | 95 | 8 |

### Machine learning and research

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 21 | Cross-validation and tuning | mean accuracy percent | 40 | 3 |
| 22 | Regularization and overfitting | fitted coefficient | 40 | 3 |
| 23 | Random forests and ensemble decisions | predicted class | 40 | 3 |
| 24 | Time series and rolling forecasts | next forecast | 40 | 3 |
| 25 | Robust anomaly detection | readings flagged | 40 | 3 |
| 26 | Principal components and feature compression | variance percent | 40 | 3 |
| 27 | Bayesian reasoning and base rates | precision percent | 40 | 3 |
| 28 | Reinforcement learning and rewards | updated action value | 40 | 3 |
| 29 | Paired trials and randomization | extreme sign patterns | 40 | 3 |
| 30 | Research design and ablation | mean gain in points | 40 | 3 |
| EXP-AI-002 | Reproduce the latency study | absolute error saved | 95 | 8 |

### Deep learning and perception

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 31 | Tensors and dense layers | trainable parameters | 40 | 3 |
| 32 | Backpropagation and the chain rule | gradient at input | 40 | 3 |
| 33 | Optimization and training loops | learned weight | 40 | 3 |
| 34 | Generalization and checkpoint selection | lowest validation loss | 40 | 3 |
| 35 | Convolution and image features | peak response | 40 | 3 |
| 36 | Image augmentation and invariance | top left value | 40 | 3 |
| 37 | Sequence models and recurrent state | state value | 40 | 3 |
| 38 | Attention and transformers | weighted output | 40 | 3 |
| 39 | Autoencoders and latent spaces | sum of squared errors | 40 | 3 |
| 40 | Generative models and denoising | remaining signal | 40 | 3 |
| EXP-AI-003 | Select a sensor checkpoint | squared validation error | 95 | 8 |

### LLM applications and agents

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 41 | Tokenization and context windows | free tokens | 45 | 3 |
| 42 | Embeddings and similarity | cosine similarity | 45 | 3 |
| 43 | Sampling and repeatable evaluation | top token probability percent | 45 | 3 |
| 44 | Prompt design and structured outputs | valid replies | 45 | 3 |
| 45 | Retrieval pipelines and chunking | chunks | 45 | 3 |
| 46 | Retrieval, ranking and evaluation | retrieval recall percent | 45 | 3 |
| 47 | Grounding and access boundaries | allowed citations | 45 | 3 |
| 48 | Fine-tuning and low-rank adapters | adapter parameters | 45 | 3 |
| 49 | Tool calling and approval | automatic reads | 45 | 3 |
| 50 | Agent orchestration and stop conditions | completed steps | 45 | 3 |
| PRJ-AI-004 | Build a grounded support assistant | approved records selected | 95 | 8 |

### AI infrastructure and MLOps

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| 51 | Quantization and memory planning | estimated GB | 45 | 3 |
| 52 | Proxmox isolation and GPU placement | unallocated GiB | 45 | 3 |
| 53 | Local model serving and benchmarks | tokens per second | 45 | 3 |
| 54 | Batching and capacity | total milliseconds | 45 | 3 |
| 55 | Cloud notebooks, APIs and spend limits | total credits | 45 | 3 |
| 56 | Experiment tracking and model registries | eligible candidates | 45 | 3 |
| 57 | Canary deployment and rollback | sample requests on canary | 45 | 3 |
| 58 | Data drift and delayed labels | distance percent | 45 | 3 |
| 59 | Reliability targets and alerting | remaining failures allowed | 45 | 3 |
| 60 | Incident response and safe automation | total minutes | 45 | 3 |
| CHG-AI-005 | Plan an isolated inference service | requests queued per minute | 95 | 8 |

### Enterprise capstone

| Unit | Topic or project | Experiment output | Minutes | Questions |
| --- | --- | --- | ---: | ---: |
| PRJ-AI-006 | Release the Allsafe incident copilot | eligible builds | 180 | 8 |
