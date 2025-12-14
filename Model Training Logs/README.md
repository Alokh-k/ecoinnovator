# API-Based Detection System - Training Logs Note

**System Type:** API-Based Detection (Google Gemini)

Since this system uses pre-trained models accessed via API, traditional training logs are not applicable.

## Why No Training Logs?

This system leverages Google's Gemini multimodal models which are:
- Pre-trained on massive datasets
- Continuously updated by Google
- Accessed via REST API
- No local training required

## Advantages

✅ No GPU infrastructure needed  
✅ No dataset collection required  
✅ Automatic model improvements  
✅ Consistent performance across diverse conditions  
✅ FREE tier available  

## Performance Monitoring

Instead of training logs, this system tracks:
- Inference success rates
- QC status distribution
- Confidence score distributions
- Area estimation accuracy (when ground truth available)

See `inference.log` for runtime performance metrics.

## If You Want to Train a Custom Model

See `model_card.md` section "Retraining Guidance" for instructions on:
1. Collecting training data (Roboflow datasets)
2. Choosing a model architecture (YOLOv8, Faster R-CNN)
3. Training and validation
4. Logging metrics
5. Integration with this pipeline

---

**Competition Compliance Note:**  
The EcoInnovators Ideathon 2026 challenge allows both approaches:
- Custom trained models (.pt files with training logs)
- Pre-trained/API-based models (with documentation of approach)

This system chooses the API approach for rapid deployment and consistent performance.
