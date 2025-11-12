# 🐙 Llama Smartypus

A Software and Data Engineering project aimed at running the cloud-based LLM named "Smartypus" (used in the Our Aquarium application) locally. This project involves preparing ETL processes for existing data, training the TinyLlama model with the generated data, and then using the created model to answer questions locally.

## 📋 Project Overview

**Smartypus** is an empathetic AI assistant that provides relationship counseling to couples. This project transforms the cloud-based Smartypus model into a locally-runnable fine-tuned TinyLlama model using real conversation data from the Our Aquarium application.

### Key Features

- 🔄 **ETL Pipeline**: Extract training data from MongoDB and transform it into model-ready format
- 🤖 **Model Fine-tuning**: Train TinyLlama-1.1B with LoRA for efficient local deployment
- 💬 **Local Inference**: Run the trained model locally without cloud dependencies
- 🌍 **Multilingual Support**: Responds in the same language as the question (Turkish/English)
- 💜 **Character Consistency**: Maintains Smartypus personality (purple octopus with yellow hearts)


## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- MongoDB Atlas connection (for data export)
- At least 8GB RAM
- CUDA-capable GPU (optional, but recommended)
- You can also check requirements.txt

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/srhtkemal/Llama_Smartypus.git
cd Llama_Smartypus
```

2. **Create virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Create a `.env` file:
```env
DB_URI= *link of db*
```

## 📊 ETL Pipeline

### Step 1: Export Data from MongoDB

```bash
python export_training_data.py
```

This script:
- Connects to MongoDB Atlas
- Extracts partner pairs, daily questions, and AI answers
- Exports to `training_data.csv`
- Provides statistics about the data

**Output Structure:**
```csv
partner1_name,partner2_name,day_no,daily_question,partner1_answer,partner2_answer,user_question,smartypus_answer
```

### Step 2: Prepare Training Dataset

```bash
python prepare_training_data.py
```

Transforms CSV data into TinyLlama's chat format:
```json
{
  "text": "<|system|>\nYou are Smartypus...\n</s>\n<|user|>\n...\n</s>\n<|assistant|>\n...\n</s>"
}
```

## 🎓 Model Training

### Fine-tune TinyLlama

```bash
python train_tinyllama.py
```

**Training Configuration:**
- **Base Model**: TinyLlama-1.1B-Chat-v1.0
- **Method**: LoRA (Low-Rank Adaptation)
- **Parameters**: 
  - LoRA rank: 32
  - Learning rate: 2e-4
  - Batch size: 1 (gradient accumulation: 2)
  - Epochs: 2
- **Hardware**: CPU-optimized (can run on GPU if available)

**Training Duration**: ~30-60 minutes (CPU) / ~10-15 minutes (GPU)

## 🧪 Testing the Model

### Interactive Mode

```bash
python test_model.py
```

**Example Conversation:**
```
🐙 Smartypus is ready! (Type 'exit' to quit)

👤 Question: How can we improve our relationship?
🐙 Smartypus is thinking...
💜 Smartypus: Keep supporting each other’s strengths!
Ali’s smile and Ayşe’s patience show how much you value one another...
```



## 📈 Performance Metrics

- **Training Examples**: ~15 conversation pairs
- **Model Size**: ~1.1B parameters (LoRA adapters: ~16M trainable)
- **Inference Speed**: ~2-5 tokens/sec (CPU) / ~20-30 tokens/sec (GPU)
- **Memory Usage**: ~4GB RAM (CPU mode)

## 🔧 Technical Details

### Data Processing Pipeline

1. **Extract**: MongoDB → Python dictionaries
2. **Transform**: Dictionaries → CSV (structured format)
3. **Load**: CSV → JSONL (LLM training format)

### Model Architecture

**This is going to be updated.

### Prompt Template

```
<|system|>
You are Smartypus, an empathetic AI assistant who provides relationship 
counseling to couples. You are a purple octopus with yellow hearts on you.
Always respond in the same language as the question asked.
</s>
<|user|>
[Context: Partner information and daily Q&A]
User Question: [Question]
</s>
<|assistant|>
[Response]
</s>
```

## 📦 Dependencies

- **torch**: Deep learning framework
- **transformers**: Hugging Face model library
- **peft**: Parameter-efficient fine-tuning
- **trl**: Transformer Reinforcement Learning
- **datasets**: Data processing
- **pymongo**: MongoDB integration
- **pandas**: Data manipulation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is developed for the Our Aquarium application.

## 👥 Authors

- **Serhat Kemal** - [GitHub](https://github.com/srhtkemal)

## 🙏 Acknowledgments

- TinyLlama team for the base model
- Hugging Face for transformers library
- Our Aquarium app users for providing training data

## 📞 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for better relationships** 🐙💜
